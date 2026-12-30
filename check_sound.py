"""Validate both NOOT bursts before packaging and inside the final executable."""
from pathlib import Path
import io
import struct
import wave

def check_sound(data):
    with wave.open(io.BytesIO(data), 'rb') as wav:
        if (wav.getnchannels(),wav.getsampwidth(),wav.getframerate(),wav.getnframes()) != (1,2,24000,20640):
            raise ValueError('Expected a 0.86 s mono PCM16 clip at 24 kHz')
        samples = struct.unpack('<20640h', wav.readframes(20640))
    def power(start,stop):
        section = samples[start*24:stop*24]
        return sum(v*v for v in section)/len(section)
    gap = power(335,425)
    for start,stop in [(60,270),(520,750)]:
        if power(start,stop) < max(1000**2, gap*2):
            raise ValueError(f'NOOT missing or too quiet at {start} ms')
    if max(map(abs,samples)) >= 32767:
        raise ValueError('NOOT audio may be clipped')
    return data

def check_package(exe,clip):
    offset=exe.find(clip)
    if offset<0:
        raise ValueError('Embedded WAV differs from validated audio')
    check_sound(exe[offset:offset+len(clip)])
    print('PASS: both NOOT bursts in embedded WAV, offset',offset)

if __name__=='__main__':
    check_package(Path('PinguSetup.exe').read_bytes(),Path('noot.wav').read_bytes())
