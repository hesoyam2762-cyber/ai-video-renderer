import unittest
from scripts.check_youtube_packaging import verify

SETUP = dict(title="How a phone finds a song",
    description="An explained fingerprint.\n\n#One #Two #Three #Four #Five #Six",
    tags=["audio matching", "fingerprint", "phone", "sound waves", "signal"],
    language="en", privacy_status="unlisted", category_id="28", made_for_kids=False)

class PackagingTests(unittest.TestCase):
    def test_valid(self):
        verify(SETUP)
    def test_invalid_fields(self):
        for change in (
            dict(made_for_kids=True), dict(made_for_kids=0), dict(privacy_status="public"),
            dict(title="x"*71), dict(description="  "), dict(tags=["same"]*5),
            dict(tags=["a", "b", "c", "d", "#e"]), dict(description="Summary\n#a #b #c"),
            dict(description="Summary\n#a #A #b #c #d #e"),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(SETUP | change)
    def test_short_chapter(self):
        meta = SETUP | dict(description=SETUP["description"].replace("\n\n", "\n\n00:00 Intro\n00:10 Middle\n00:20 Ending\n\n"))
        verify(meta, 30)
        with self.assertRaises(ValueError):
            verify(meta, 28)

if __name__ == "__main__":
    unittest.main()
