from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from extras.conditions import Condition, ConditionSet
from extras.models import Webhook


class ConditionTest(SimpleTestCase):
    def test_operators(self):
        # (name, value, op, data that matches, data that does not match)
        cases = [
            ("eq", "a", Condition.EQ, {"x": "a"}, {"x": "b"}),
            ("gt", 5, Condition.GT, {"x": 6}, {"x": 5}),
            ("gte equal", 5, Condition.GTE, {"x": 5}, {"x": 4}),
            ("gte greater", 5, Condition.GTE, {"x": 6}, {"x": 4}),
            ("lt", 5, Condition.LT, {"x": 4}, {"x": 5}),
            ("lte equal", 5, Condition.LTE, {"x": 5}, {"x": 6}),
            ("lte less", 5, Condition.LTE, {"x": 4}, {"x": 6}),
            ("in", [1, 2], Condition.IN, {"x": 2}, {"x": 3}),
            ("contains str", "ab", Condition.CONTAINS, {"x": "xaby"}, {"x": "xy"}),
            ("contains list", 2, Condition.CONTAINS, {"x": [1, 2]}, {"x": [1, 3]}),
            ("regex", r"^AS\d+$", Condition.REGEX, {"x": "AS64500"}, {"x": "ASN"}),
        ]
        for name, value, op, match, no_match in cases:
            with self.subTest(name):
                condition = Condition("x", value, op)
                self.assertTrue(condition.eval(match))
                self.assertFalse(condition.eval(no_match))

    def test_negate(self):
        condition = Condition("x", 1, negate=True)
        self.assertFalse(condition.eval({"x": 1}))
        self.assertTrue(condition.eval({"x": 2}))

    def test_attribute_paths(self):
        data = {"a": {"b": {"c": 1}}, "n": None, "items": [{"id": 1}, {"id": 2}]}
        self.assertTrue(Condition("a.b.c", 1).eval(data))
        self.assertFalse(Condition("a.b.c", 2).eval(data))
        # A path through a list collects the key from every item
        self.assertTrue(Condition("items.id", [1, 2]).eval(data))
        self.assertTrue(Condition("items.id", 2, Condition.CONTAINS).eval(data))
        # A missing key evaluates as None
        self.assertTrue(Condition("missing", None).eval(data))
        self.assertTrue(Condition("a.missing", None).eval(data))
        self.assertFalse(Condition("missing", 1).eval(data))
        # A None along the path is caught and evaluates as None
        self.assertTrue(Condition("n.deeper", None).eval(data))
        # A non-dict along the path is caught too
        self.assertTrue(Condition("a.b.c.d", None).eval(data))

    def test_invalid_construction(self):
        with self.assertRaisesMessage(
            ValueError, "Unknown operator: nope. Must be one of: eq, gt, gte, lt, lte, in, contains, regex"
        ):
            Condition("x", 1, op="nope")
        with self.assertRaisesMessage(ValueError, "Unsupported value type: <class 'dict'>"):
            Condition("x", {})
        with self.assertRaisesMessage(ValueError, "Invalid type for regex operation: <class 'int'>"):
            Condition("x", 1, Condition.REGEX)
        with self.assertRaisesMessage(ValueError, "Invalid type for gt operation: <class 'str'>"):
            Condition("x", "a", Condition.GT)
        with self.assertRaisesMessage(ValueError, "Invalid type for in operation: <class 'str'>"):
            Condition("x", "a", Condition.IN)
        with self.assertRaisesMessage(ValueError, "Invalid type for gt operation: <class 'bool'>"):
            Condition("x", True, Condition.GT)
        with self.assertRaisesMessage(ValueError, "Invalid type for contains operation: <class 'NoneType'>"):
            Condition("x", None, Condition.CONTAINS)


class ConditionSetTest(SimpleTestCase):
    def test_logic(self):
        rule_a = {"attr": "a", "value": 1}
        rule_b = {"attr": "b", "value": 2}
        cases = [
            ("and both", "and", {"a": 1, "b": 2}, True),
            ("and one", "and", {"a": 1, "b": 0}, False),
            ("or one", "or", {"a": 1, "b": 0}, True),
            ("or none", "or", {"a": 0, "b": 0}, False),
        ]
        for name, logic, data, expected in cases:
            with self.subTest(name):
                self.assertIs(ConditionSet({logic: [rule_a, rule_b]}).eval(data), expected)

    def test_nesting(self):
        ruleset = ConditionSet(
            {"and": [{"attr": "a", "value": 1}, {"or": [{"attr": "b", "value": 2}, {"attr": "c", "value": 3}]}]}
        )
        self.assertIsInstance(ruleset.conditions[1], ConditionSet)
        self.assertTrue(ruleset.eval({"a": 1, "c": 3}))
        self.assertFalse(ruleset.eval({"a": 1, "b": 0, "c": 0}))
        self.assertFalse(ruleset.eval({"a": 0, "b": 2}))

    def test_logic_case(self):
        rule_a = {"attr": "a", "value": 1}
        rule_b = {"attr": "b", "value": 2}
        self.assertTrue(ConditionSet({"AND": [rule_a, rule_b]}).eval({"a": 1, "b": 2}))
        self.assertFalse(ConditionSet({"AND": [rule_a, rule_b]}).eval({"a": 1, "b": 0}))
        self.assertTrue(ConditionSet({"Or": [rule_a, rule_b]}).eval({"a": 1, "b": 0}))
        self.assertFalse(ConditionSet({"Or": [rule_a, rule_b]}).eval({"a": 0, "b": 0}))
        # A nested set is recognised whatever the case of its logic key
        ruleset = ConditionSet({"and": [rule_a, {"OR": [rule_b]}]})
        self.assertIsInstance(ruleset.conditions[1], ConditionSet)
        self.assertTrue(ruleset.eval({"a": 1, "b": 2}))
        self.assertFalse(ruleset.eval({"a": 1, "b": 0}))

    def test_empty_sets(self):
        self.assertTrue(ConditionSet({"and": []}).eval({}))
        self.assertFalse(ConditionSet({"or": []}).eval({}))

    def test_invalid_rulesets(self):
        with self.assertRaisesMessage(ValueError, "Ruleset must be a dictionary, not <class 'list'>."):
            ConditionSet([])
        with self.assertRaisesMessage(ValueError, "Ruleset must have exactly one logical operator (found 0)"):
            ConditionSet({})
        with self.assertRaisesMessage(ValueError, "Ruleset must have exactly one logical operator (found 2)"):
            ConditionSet({"and": [], "or": []})
        with self.assertRaisesMessage(ValueError, "Invalid logic type: xor (must be 'and' or 'or')"):
            ConditionSet({"xor": []})
        with self.assertRaisesMessage(ValueError, "Invalid logic type: 1 (must be 'and' or 'or')"):
            ConditionSet({1: []})
        with self.assertRaisesMessage(ValueError, "Unknown operator: nope. Must be one of:"):
            ConditionSet({"and": [{"attr": "a", "value": 1, "op": "nope"}]})

    def test_invalid_rules(self):
        with self.assertRaisesMessage(ValueError, "Condition is missing required key(s): value"):
            ConditionSet({"and": [{"attr": "a"}]})
        with self.assertRaisesMessage(ValueError, "Condition is missing required key(s): attr, value"):
            ConditionSet({"and": [{"op": "eq"}]})
        with self.assertRaisesMessage(ValueError, "Condition has unknown key(s): operator"):
            ConditionSet({"and": [{"attr": "a", "value": 1, "operator": "eq"}]})
        with self.assertRaisesMessage(ValueError, "Condition must be a dictionary, not <class 'str'>."):
            ConditionSet({"and": ["a"]})
        with self.assertRaisesMessage(ValueError, "Condition must be a dictionary, not <class 'int'>."):
            ConditionSet({"or": [1]})


class WebhookConditionsCleanTest(SimpleTestCase):
    def webhook(self, conditions):
        return Webhook(name="w", type_create=True, payload_url="https://example.net/", conditions=conditions)

    def test_clean(self):
        self.webhook({"and": [{"attr": "a", "value": 1}]}).clean()
        self.webhook({"AND": [{"attr": "a", "value": 1}]}).clean()
        with self.assertRaisesMessage(ValidationError, "Invalid logic type: xor (must be 'and' or 'or')") as cm:
            self.webhook({"xor": []}).clean()
        self.assertEqual(list(cm.exception.error_dict), ["conditions"])
        with self.assertRaisesMessage(ValidationError, "Condition is missing required key(s): value") as cm:
            self.webhook({"and": [{"attr": "a"}]}).clean()
        self.assertEqual(list(cm.exception.error_dict), ["conditions"])
        with self.assertRaisesMessage(ValidationError, "Condition has unknown key(s): operator") as cm:
            self.webhook({"and": [{"attr": "a", "value": 1, "operator": "eq"}]}).clean()
        self.assertEqual(list(cm.exception.error_dict), ["conditions"])
