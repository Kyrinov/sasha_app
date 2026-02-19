import pygame.mixer
import random
import math
import numpy as np

class Audio:
    def __init__(self):
        self.enabled = True
        self.sample_rate = 44100
        self.sounds = {}
        self.generate_all_sounds()

    def format_wave(self, data, channels=2):
        data = np.array(data, dtype='<h')
        if channels == 2:
            stereo = np.column_stack((data, data))
        else:
            stereo = np.column_stack((data, data))
        return stereo

    def generate_tone(self, freq, duration, volume=0.3, wave_type='sine'):
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, False)
        if wave_type == 'sine':
            wave = np.sin(2 * np.pi * freq * t)
        elif wave_type == 'square':
            wave = np.sign(np.sin(2 * np.pi * freq * t))
        elif wave_type == 'sawtooth':
            wave = 2 * (t * freq - np.floor(t * freq + 0.5))
        elif wave_type == 'noise':
            wave = np.random.uniform(-1, 1, n_samples)
        else:
            wave = np.sin(2 * np.pi * freq * t)

        wave = wave * volume * 32767
        wave = np.clip(wave, -32767, 32767)
        return wave.astype('<h')

    def generate_bell(self, freq, duration=0.5):
        samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, samples, False)

        main_wave = np.sin(2 * np.pi * freq * t)
        main_wave = main_wave * 0.6 * 32767

        overtone_wave = np.sin(2 * np.pi * freq * 2 * t) * 0.3 * 32767 * np.exp(-t * 5)

        combined = (main_wave + overtone_wave) / 2
        combined = np.clip(combined, -32767, 32767)

        return combined.astype('<h')

    def generate_noise(self, duration, volume=0.2):
        samples = int(self.sample_rate * duration)
        noise = np.random.uniform(-volume * 32767, volume * 32767, samples)
        return noise.astype('<h')

    def generate_screech(self):
        samples = int(self.sample_rate * 0.3)
        t = np.linspace(0, 0.3, samples, False)

        freqs = np.linspace(1500, 300, samples)
        wave = np.sin(2 * np.pi * freqs * t)

        envelope = np.linspace(0, 1, samples, endpoint=False)
        envelope = envelope * np.exp(-(t * 20))

        wave = wave * envelope * 0.4 * 32767
        return wave.astype('<h')

    def generate_low_rumble(self):
        samples = int(self.sample_rate * 0.5)
        t = np.linspace(0, 0.5, samples, False)

        base_freq = 80
        wave1 = np.sin(2 * np.pi * base_freq * t)
        wave2 = np.sin(2 * np.pi * base_freq * 1.5 * t)

        envelope = np.linspace(0, 1, samples)
        envelope = envelope * np.exp(-(t * 3))

        wave = (wave1 * 0.6 + wave2 * 0.4) * envelope * 0.2 * 32767
        return wave.astype('<h')

    def generate_ominous_bell(self):
        samples = int(self.sample_rate * 0.4)
        t = np.linspace(0, 0.4, samples, False)

        freqs = [110, 165, 220, 165, 110, 82]
        wave = np.zeros(samples, dtype='<h')

        for i, freq in enumerate(freqs):
            note_start = int(i * samples // len(freqs))
            if i < len(freqs) - 1:
                note_end = int((i + 1) * samples // len(freqs))
            else:
                note_end = samples

            note_duration = note_end - note_start
            if note_duration > 0:
                note_t = np.linspace(0, note_duration / self.sample_rate, note_duration, False)
                note_wave = np.sin(2 * np.pi * freq * note_t)
                envelope = np.exp(-t[:note_duration] * 5)

                wave[note_start:note_end] = (note_wave * envelope * 0.25 * 32767).astype('<h')

        return wave.astype('<h')

    def generate_occult_chord(self):
        samples = int(self.sample_rate * 1.5)
        t = np.linspace(0, 1.5, samples, False)

        freq_base = 55
        frequencies = [freq_base, freq_base * 1.5, freq_base * 2, freq_base * 2.5]

        wave = np.zeros(samples, dtype=np.float64)
        weights = [0.4, 0.3, 0.2, 0.1]

        for i, freq in enumerate(frequencies):
            freq_wave = np.sin(2 * np.pi * freq * t)
            wave += freq_wave * weights[i]

        envelope = np.linspace(0, 1, samples)
        wave = wave * envelope * 0.15 * 32767
        wave += np.random.uniform(-0.03 * 32767, 0.03 * 32767, samples)

        wave = np.clip(wave, -32767, 32767)
        return wave.astype('<h')

    def generate_dungeon_drone(self):
        samples = int(self.sample_rate * 4)
        t = np.linspace(0, 4, samples, False)

        freqs = [40, 60, 80]
        weights = [0.4, 0.35, 0.25]

        wave = np.zeros(samples, dtype=np.float64)

        for i, freq in enumerate(freqs):
            freq_wave = np.sin(2 * np.pi * freq * t)

            modulation = 1 + 0.1 * np.sin(2 * np.pi * 0.5 * t)

            weighted_wave = freq_wave * modulation * weights[i]

            wave += weighted_wave

        envelope = np.exp(-t * 0.3)
        wave = wave * envelope * 0.1 * 32767

        wave = np.clip(wave, -32767, 32767)
        return wave.astype('<h')

    def generate_suspense_buildup(self, duration=2.0):
        samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, samples, False)

        wave = np.zeros(samples, dtype=np.float64)

        frequencies = [60, 75, 100, 130]
        phases = [0.0, 0.3, 0.6, 0.9]

        for i, freq in enumerate(frequencies):
            phase = phases[i]
            freq_wave = np.sin(2 * np.pi * freq * t + phase)

            intensity = (i + 1) / len(frequencies) * 0.2
            envelope = np.sin(t * np.pi)

            wave += freq_wave * intensity * envelope * 32767

        wave += np.random.uniform(-0.02 * 32767, 0.02 * 32767, samples)

        wave = np.clip(wave, -32767, 32767)
        return wave.astype('<h')

    def generate_bounce(self):
        samples = int(self.sample_rate * 0.1)
        t = np.linspace(0, 0.1, samples, False)

        freq = 400
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.linspace(1, 0.3, samples)
        wave = wave * envelope * 0.25 * 32767

        return wave.astype('<h')

    def generate_footstep(self):
        samples = int(self.sample_rate * 0.08)
        t = np.linspace(0, 0.08, samples, False)

        freq = 200
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.linspace(0.3, 0, samples)
        wave = wave * envelope * 0.2 * 32767

        wave += np.random.uniform(-100, 100, samples)

        return wave.astype('<h')

    def generate_monster_stomp(self):
        samples = int(self.sample_rate * 0.3)
        t = np.linspace(0, 0.3, samples, False)

        freq = 100
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.linspace(1, 0.1, samples)

        noise = np.random.uniform(-1, 1, samples) * 0.2 * envelope * 32767
        wave = wave * envelope * 0.4 * 32767 + noise

        return wave.astype('<h')

    def generate_drip(self):
        samples = int(self.sample_rate * 0.15)
        t = np.linspace(0, 0.15, samples, False)

        freq = 800
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.exp(-(t * 40))
        wave = wave * envelope * 0.15 * 32767

        wave += np.random.uniform(-500, 500, samples)

        return wave.astype('<h')

    def generate_victory(self, note_num):
        duration = 0.15
        freqs = [523, 587, 659, 698, 783, 880, 988, 1046]

        samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, samples, False)

        freq = freqs[note_num] if note_num < len(freqs) else freqs[0]
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.exp(-(t * 15))

        wave = wave * envelope * 0.25 * 32767
        return wave.astype('<h')

    def generate_death(self):
        samples = int(self.sample_rate * 0.7)
        t = np.linspace(0, 0.7, samples, False)

        freqs = np.linspace(523, 100, samples)
        wave = np.sin(2 * np.pi * freqs * t)

        envelope = np.linspace(0.5, 0, samples)
        wave = wave * envelope * 0.3 * 32767

        wave += np.random.uniform(-500, 500, samples)

        return wave.astype('<h')

    def generate_menu_hover(self):
        samples = int(self.sample_rate * 0.1)
        t = np.linspace(0, 0.1, samples, False)

        freq = 600
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.linspace(0, 1, samples)
        wave = wave * envelope * 0.15 * 32767

        return wave.astype('<h')

    def generate_switch(self):
        samples = int(self.sample_rate * 0.05)
        t = np.linspace(0, 0.05, samples, False)

        freq = 1000
        wave = np.sin(2 * np.pi * freq * t)

        envelope = np.linspace(0, 1, samples) * np.exp(-(t * 30))

        wave = wave * envelope * 0.3 * 32767

        return wave.astype('<h')

    def generate_heartbeat(self):
        samples = int(self.sample_rate * 0.3)
        t = np.linspace(0, 0.3, samples, False)

        wave = np.zeros(samples, dtype='<h')

        beat_times = [0.0, 0.15]
        for bt in beat_times:
            beat_samples = int(self.sample_rate * 0.1)
            bt_t = np.linspace(bt, bt + 0.1, beat_samples, False)
            beat_wave = np.sin(2 * np.pi * 150 * bt_t) * 0.5 * 32767
            bt_start = int(self.sample_rate * bt)
            wave[bt_start:bt_start + beat_samples] = beat_wave.astype('<h')

        envelope = np.exp(-(t * 5))
        wave = wave * envelope * 0.2 * 32767

        return wave.astype('<h')

    def apply_reverb(self, data, decay=0.7, delay=0.05):
        samples = len(data)
        reverb_samples = int(self.sample_rate * delay)

        reverb = np.zeros(samples + reverb_samples, dtype=np.float64)
        reverb[reverb_samples:] = data[:samples].astype(np.float64)

        reverb = reverb * decay

        reverb = np.clip(reverb, -32767, 32767)
        return reverb[:samples].astype('<h')

    def generate_music_track(self, track_num):
        samples_per_track = int(self.sample_rate * 30)
        track = np.zeros(samples_per_track, dtype=np.float64)

        if track_num == 0:
            main_theme = self.generate_dungeon_drone()

            for i in range(15):
                bell = self.generate_ominous_bell()
                start_offset = int(i * samples_per_track // 15)
                bell_samples = min(len(bell), samples_per_track - start_offset)

                track[start_offset:start_offset + bell_samples] += bell[:bell_samples] * 0.5

        elif track_num == 1:
            track = self.generate_suspense_buildup(2.0)

        elif track_num == 2:
            for i in range(20):
                chord = self.generate_occult_chord()
                start_offset = int(i * samples_per_track // 20)
                chord_samples = min(len(chord), samples_per_track - start_offset)

                track[start_offset:start_offset + chord_samples] += chord[:chord_samples]

        track = np.clip(track, -32767, 32767)
        track = self.format_wave(track, channels=2)

        return track

    def generate_all_sounds(self):
        print("Generating sound effects...")
        # pygame.mixer.pre_init() has already been called in main.py

        self.sounds['bounce'] = self.generate_bounce()
        self.sounds['footstep'] = self.generate_footstep()
        self.sounds['monster_stomp'] = self.generate_monster_stomp()
        self.sounds['drip'] = self.generate_drip()
        self.sounds['death'] = self.generate_death()
        self.sounds['menu_hover'] = self.generate_menu_hover()
        self.sounds['switch'] = self.generate_switch()
        self.sounds['heartbeat'] = self.generate_heartbeat()
        self.sounds['victory_0'] = self.generate_victory(0)
        self.sounds['victory_1'] = self.generate_victory(1)
        self.sounds['victory_2'] = self.generate_victory(2)
        self.sounds['victory_3'] = self.generate_victory(3)
        self.sounds['victory_4'] = self.generate_victory(4)
        self.sounds['victory_5'] = self.generate_victory(5)
        self.sounds['victory_6'] = self.generate_victory(6)
        self.sounds['victory_7'] = self.generate_victory(7)
        self.sounds['low_rumble'] = self.generate_low_rumble()

        self.music_tracks = {}
        for i in range(3):
            music_data = self.generate_music_track(i)
            self.music_tracks[f'music_track_{i}'] = music_data

        for name, data in self.sounds.items():
            data = self.format_wave(data, channels=2)
            sound = pygame.mixer.Sound(buffer=data)
            self.sounds[name] = sound

        for name, data in self.music_tracks.items():
            sound = pygame.mixer.Sound(buffer=data)
            self.sounds[name] = sound

        print(f"Generated {len(self.sounds)} sound effects and {len(self.music_tracks)} music tracks")

    def play(self, sound_name):
        if self.enabled and sound_name in self.sounds:
            self.sounds[sound_name].play()

    def play_music(self, track_name):
        if self.enabled and track_name in self.sounds:
            pygame.mixer.stop()
            self.sounds[track_name].play(loops=-1)

    def stop_music(self):
        pygame.mixer.stop()

    def play_death(self):
        if self.enabled and 'death' in self.sounds:
            self.sounds['death'].play()

    def play_victory_note(self, note):
        if self.enabled and f'victory_{note}' in self.sounds:
            self.sounds[f'victory_{note}'].play()

    def play_switch(self):
        if self.enabled and 'switch' in self.sounds:
            self.sounds['switch'].play()

    def play_menu_hover(self):
        if self.enabled and 'menu_hover' in self.sounds:
            self.sounds['menu_hover'].play()

    def play_bounce(self):
        if self.enabled and 'bounce' in self.sounds:
            self.sounds['bounce'].play()

    def play_monster_stomp(self):
        if self.enabled and 'monster_stomp' in self.sounds:
            self.sounds['monster_stomp'].play()

    def set_enabled(self, enabled):
        self.enabled = enabled