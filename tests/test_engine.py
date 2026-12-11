import unittest,tempfile,pathlib,subprocess,json
from engine import validate,demo
class Tests(unittest.TestCase):
    def test_valid(self):validate("A boat",33,42)
    def test_invalid(self):
        for args in [("",33,42),("a",32,42),("a",17,-1),("a",True,1)]:
            with self.assertRaises(ValueError):validate(*args)
    def test_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"video.mp4";demo(p,17)
            info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(p)]))
            self.assertEqual(info["streams"][0]["codec_name"],"h264")
            self.assertEqual(int(info["streams"][0]["nb_frames"]),17)
