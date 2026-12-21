"""Android audio adapter tests using a fake native MediaPlayer."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from musicbox.android_support import AndroidMediaSound, SUPPORTED_MEDIA


class FakeMediaPlayer:
    def __init__(self):
        self.duration = 30000
        self.position = 12000
        self.playing = False
        self.volume = (1.0, 1.0)
        self.released = False

    def getDuration(self):
        return self.duration

    def getCurrentPosition(self):
        return self.position

    def isPlaying(self):
        return self.playing

    def setVolume(self, left, right):
        self.volume = (left, right)

    def start(self):
        self.playing = True

    def pause(self):
        self.playing = False

    def seekTo(self, value):
        self.position = value

    def release(self):
        self.released = True


player = FakeMediaPlayer()
sound = AndroidMediaSound(player)
assert sound.length == 30
assert sound.get_pos() == 12
sound.volume = 0.4
assert player.volume == (0.4, 0.4)
sound.play()
assert sound.state == 'play'
sound.stop()
assert sound.state == 'stop' and sound.get_pos() == 0
assert {'.m4a', '.mp3', '.lrc', '.txt', '.jpg'} <= SUPPORTED_MEDIA
sound.release()
assert player.released

print('OK: adaptador de audio Android, controles de reproducción y formatos móviles.')
