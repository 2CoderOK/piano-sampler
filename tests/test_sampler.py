from unittest.mock import MagicMock, patch

import mido
import pytest

# Importing directly from your main package
from piano_sampler.main import Sampler, main, make_note_handler


@pytest.fixture
def mock_mixer():
    """Provides a mocked pygame mixer to avoid requiring actual audio hardware."""
    mixer = MagicMock()
    mixer.Sound = MagicMock()
    return mixer


@pytest.fixture
def sampler(mock_mixer):
    """Provides a Sampler instance with mocked sound loading."""
    # We patch _load_sounds so it doesn't try to read real zips/files during tests
    with patch("piano_sampler.main.Sampler._load_sounds"):
        s = Sampler(mix=mock_mixer, polyphony=32, ignore_velocity=False)
        # Inject a mock sound for testing play/stop logic on middle C (note 60)
        s.sounds[60] = MagicMock()
        return s


def test_build_mappings(sampler):
    """Test if MIDI note numbers map to the correct pitch and octave filenames."""
    # Note 24 should be C1
    assert sampler.id_to_file[24] == "Piano.ff.C1.flac"
    # Note 35 should be B1
    assert sampler.id_to_file[35] == "Piano.ff.B1.flac"
    # Note 36 should be C2
    assert sampler.id_to_file[36] == "Piano.ff.C2.flac"
    # Note 95 should be B6
    assert sampler.id_to_file[95] == "Piano.ff.B6.flac"


def test_play_note_applies_velocity(sampler):
    """Test that playing a note sets the correct volume and triggers play."""
    sampler.play(note_id=60, vel=64)
    sound_mock = sampler.sounds[60]

    sound_mock.fadeout.assert_called_with(150)
    # Volume should be velocity / 127
    sound_mock.set_volume.assert_called_with(64 / 127.0)
    sound_mock.play.assert_called_once()


def test_play_note_ignore_velocity(mock_mixer):
    """Test that velocity is ignored if the flag is set."""
    with patch("piano_sampler.main.Sampler._load_sounds"):
        s = Sampler(mix=mock_mixer, ignore_velocity=True)
        s.sounds[60] = MagicMock()

        s.play(note_id=60, vel=64)
        # set_volume shouldn't be called based on velocity if we ignore it
        s.sounds[60].set_volume.assert_not_called()


def test_note_handler_routes_messages(sampler):
    """Test that MIDI note_on and note_off messages route to play() and stop()."""
    handler = make_note_handler(sampler)

    # Test note_on
    msg_on = mido.Message("note_on", note=60, velocity=100)
    with patch.object(sampler, "play") as mock_play:
        handler(msg_on)
        mock_play.assert_called_once_with(60, 100)

    # Test note_off
    msg_off = mido.Message("note_off", note=60, velocity=0)
    with patch.object(sampler, "stop") as mock_stop:
        handler(msg_off)
        mock_stop.assert_called_once_with(60)


def test_sustain_pedal_logic(sampler):
    """Test that the sustain pedal queues note_offs and releases them when lifted."""
    handler = make_note_handler(sampler)

    # 1. Press sustain pedal (CC 64)
    msg_pedal_down = mido.Message("control_change", control=64, value=127)
    handler(msg_pedal_down)
    assert sampler.pedal_pressed is True

    # 2. Trigger note_off while pedal is pressed
    msg_off = mido.Message("note_off", note=60, velocity=0)
    with patch.object(sampler, "stop") as mock_stop:
        handler(msg_off)
        # Should NOT stop the sound yet
        mock_stop.assert_not_called()
        # Should be queued instead
        assert 60 in sampler.note_off_q

    # 3. Release sustain pedal
    msg_pedal_up = mido.Message("control_change", control=64, value=0)
    with patch.object(sampler, "stop") as mock_stop:
        handler(msg_pedal_up)
        assert sampler.pedal_pressed is False
        # NOW the queued note should stop
        mock_stop.assert_called_once_with(60)
        assert len(sampler.note_off_q) == 0


def test_note_on_velocity_zero_is_note_off(sampler):
    """Many keyboards send "note on, velocity 0" to release a key."""
    handler = make_note_handler(sampler)

    with patch.object(sampler, "play") as mock_play, patch.object(sampler, "stop") as mock_stop:
        handler(mido.Message("note_on", note=60, velocity=0))
        mock_play.assert_not_called()
        mock_stop.assert_called_once_with(60)


def test_note_on_velocity_zero_is_held_by_pedal(sampler):
    """A velocity-0 release while the pedal is down waits for the pedal."""
    handler = make_note_handler(sampler)
    handler(mido.Message("control_change", control=64, value=127))

    with patch.object(sampler, "stop") as mock_stop:
        handler(mido.Message("note_on", note=60, velocity=0))
        mock_stop.assert_not_called()
        assert sampler.note_off_q == [60]


def test_note_off_is_queued_once(sampler):
    """Releasing the same key twice under the pedal stops it only once."""
    handler = make_note_handler(sampler)
    handler(mido.Message("control_change", control=64, value=127))
    handler(mido.Message("note_off", note=60))
    handler(mido.Message("note_off", note=60))
    assert sampler.note_off_q == [60]

    with patch.object(sampler, "stop") as mock_stop:
        handler(mido.Message("control_change", control=64, value=0))
        mock_stop.assert_called_once_with(60)


@pytest.mark.parametrize(
    ("value", "pressed"), [(0, False), (1, False), (63, False), (64, True), (127, True)]
)
def test_sustain_pedal_threshold(sampler, value, pressed):
    """CC 64 values 64-127 mean pressed, 0-63 released (MIDI spec)."""
    handler = make_note_handler(sampler)
    handler(mido.Message("control_change", control=64, value=value))
    assert sampler.pedal_pressed is pressed


def test_stop_all(sampler):
    """stop_all fades every note out and drops notes held by the pedal."""
    sampler.sounds[62] = MagicMock()
    sampler.pedal_pressed = True
    sampler.note_off_q = [60, 62]

    sampler.stop_all()

    sampler.sounds[60].fadeout.assert_called_once()
    sampler.sounds[62].fadeout.assert_called_once()
    assert sampler.note_off_q == []
    assert sampler.pedal_pressed is False


def test_packaged_samples_load(mock_mixer):
    """With no samples_path the samples packaged with piano-sampler are used."""
    s = Sampler(mix=mock_mixer, samples_path=None)
    assert len(s.sounds) == len(s.id_to_file) == 72


def test_missing_samples_path_falls_back_to_packaged(mock_mixer, tmp_path):
    """A samples_path that doesn't exist (the CLI default) uses the packaged samples."""
    s = Sampler(mix=mock_mixer, samples_path=tmp_path / "piano_samples.zip")
    assert len(s.sounds) == 72


def test_list_ports_shows_indices(caplog):
    """--list-ports prints the 0-based index used by --port."""
    with patch("piano_sampler.main.mido.get_input_names", return_value=["Keys A", "Keys B"]):
        with caplog.at_level("INFO"):
            main(["--list-ports"])
    assert "0: Keys A" in caplog.text
    assert "1: Keys B" in caplog.text
