import unittest

from mergible import polish, reconcile, report


class ReviewTests(unittest.TestCase):
    def test_two_additions(self):
        a = "| A | [a](a.md) |\n"
        b = "| B | [b](b.md) |\n"
        c = "| C | [c](c.md) |\n"
        d = "| D | [d](d.md) |\n"
        for current in (a+b+d, a+b+c+d):
            self.assertEqual(reconcile(a+d, current, a+c+d), a+b+c+d)
        for current in (a, a+c.replace("C", "X")+d, a+"## Heading\n"+d):
            with self.assertRaises(ValueError):
                reconcile(a+d, current, a+c+d)

    def test_preservation(self):
        protected = "> 題詞 \n段落  \n~~~md\ncode \n~~~\n"
        result = polish(protected + "末行 \n\n")
        self.assertEqual(result, protected + "末行\n")
        self.assertEqual(polish(result), result)
        for bad in ("<<<<<<< HEAD\nx", "~~~\nopen"):
            with self.assertRaises(ValueError):
                polish(bad)

    def test_rollup(self):
        pr = dict(state="OPEN", isDraft=False, mergeable="MERGEABLE")
        self.assertTrue(report(pr))
        for state in ("QUEUED", "FAILURE", "SKIPPED", "CANCELLED", "SUCCESS"):
            pr["statusCheckRollup"] = [
                dict(status="COMPLETED", conclusion=state), dict(state="SUCCESS")]
            self.assertEqual(bool(report(pr)), state != "SUCCESS")
        pr["mergeable"] = "CONFLICTING"
        self.assertTrue(report(pr))
