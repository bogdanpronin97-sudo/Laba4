import os
import argparse

# ==================== СПИСОК ЖАНРОВ ID3v1 ====================
GENRES = [
    "Blues", "Classic Rock", "Country", "Dance", "Disco", "Funk", "Grunge",
    "Hip-Hop", "Jazz", "Metal", "New Age", "Oldies", "Other", "Pop", "R&B",
    "Rap", "Reggae", "Rock", "Techno", "Industrial", "Alternative", "Ska",
    "Death Metal", "Pranks", "Soundtrack", "Euro-Techno", "Ambient", "Trip-Hop",
    "Vocal", "Jazz+Funk", "Fusion", "Trance", "Classical", "Instrumental",
    "Acid", "House", "Game", "Sound Clip", "Gospel", "Noise", "Alternative Rock",
    "Bass", "Soul", "Punk", "Space", "Meditative", "Instrumental Pop",
    "Instrumental Rock", "Ethnic", "Gothic", "Darkwave", "Techno-Industrial",
    "Electronic", "Pop-Folk", "Eurodance", "Dream", "Southern Rock", "Comedy",
    "Cult", "Gangsta", "Top 40", "Christian Rap", "Pop/Funk", "Jungle",
    "Native US", "Cabaret", "New Wave", "Psychedelic", "Rave", "Showtunes",
    "Trailer", "Lo-Fi", "Tribal", "Acid Punk", "Acid Jazz", "Polka", "Retro",
    "Musical", "Rock & Roll", "Hard Rock", "Folk", "Folk-Rock", "National Folk",
    "Swing", "Fast Fusion", "Bebob", "Latin", "Revival", "Celtic", "Bluegrass",
    "Avantgarde", "Gothic Rock", "Progressive Rock", "Psychedelic Rock",
    "Symphonic Rock", "Slow Rock", "Big Band", "Chorus", "Easy Listening",
    "Acoustic", "Humour", "Speech", "Chanson", "Opera", "Chamber Music",
    "Sonata", "Symphony", "Booty Bass", "Primus", "Porn Groove", "Satire",
    "Slow Jam", "Club", "Tango", "Samba", "Folklore", "Ballad", "Power Ballad",
    "Rhythmic Soul", "Freestyle", "Duet", "Punk Rock", "Drum Solo", "Acapella",
    "Euro-House", "Dance Hall", "Goa", "Drum & Bass", "Club-House",
    "Hardcore", "Terror", "Indie", "BritPop", "Negerpunk", "Polsk Punk",
    "Beat", "Christian Gangsta Rap", "Heavy Metal", "Black Metal", "Crossover",
    "Contemporary Christian", "Christian Rock", "Merengue", "Salsa",
    "Thrash Metal", "Anime", "Jpop", "Synthpop"
]

def read_id3v1_tag(filename):
    try:
        with open(filename, 'rb') as f:
            f.seek(-128, os.SEEK_END)
            data = f.read(128)
            return data if len(data) == 128 and data[:3] == b'TAG' else None
    except:
        return None


def parse_id3v1(data):
    if not data:
        return None
    try:
        title  = data[3:33].decode('latin1', errors='replace').strip('\x00')
        artist = data[33:63].decode('latin1', errors='replace').strip('\x00')
        album  = data[63:93].decode('latin1', errors='replace').strip('\x00')
        year   = data[93:97].decode('latin1', errors='replace').strip('\x00')
        track  = data[126] if data[125] == 0 else 0
        genre_id = data[127]

        genre = GENRES[genre_id] if genre_id < len(GENRES) else f"Unknown ({genre_id})"

        return {
            'title': title or "Unknown",
            'artist': artist or "Unknown Artist",
            'album': album or "Unknown Album",
            'year': year,
            'track': track if track != 0 else None,
            'genre': genre,
            'genre_id': genre_id,
            'raw': data
        }
    except:
        return None


def create_id3v1_tag(artist, title, album, year="2025", track=1, genre_id=17):
    title_b  = (title.encode('latin1', errors='replace')[:30] + b'\x00'*30)[:30]
    artist_b = (artist.encode('latin1', errors='replace')[:30] + b'\x00'*30)[:30]
    album_b  = (album.encode('latin1', errors='replace')[:30] + b'\x00'*30)[:30]
    year_b   = (str(year)[:4].encode('latin1') + b'\x00'*4)[:4]
    comment_b = b'\x00'*28

    tag = b'TAG' + title_b + artist_b + album_b + year_b + comment_b + b'\x00' + bytes([track]) + bytes([genre_id])
    return tag


def write_id3v1(filename, tag):
    try:
        with open(filename, 'rb+') as f:
            f.seek(-128, os.SEEK_END)
            if f.read(3) == b'TAG':
                f.seek(-128, os.SEEK_END)
            else:
                f.seek(0, os.SEEK_END)
            f.write(tag)
        return True
    except:
        return False


def hex_dump(data):
    lines = []
    for i in range(0, len(data), 16):
        chunk = data[i:i+16]
        hex_str = ' '.join(f'{b:02X}' for b in chunk)
        ascii_str = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in chunk)
        lines.append(f"{i:04X}: {hex_str:<47} {ascii_str}")
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='ID3v1 Tag Reader')
    parser.add_argument('directory', nargs='?', default='музыка', 
                        help='Папка с mp3 (по умолчанию - "музыка")')
    parser.add_argument('-d', '--dump', action='store_true', help='Вывести hex-дамп')
    parser.add_argument('-g', '--genre', type=int, default=17, help='Номер жанра (17 = Rock)')
    parser.add_argument('-t', '--track-start', type=int, default=1, help='Начальный номер трека')

    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # По умолчанию используем папку "музыка"
    target_dir = os.path.join(script_dir, args.directory)
    
    # Если папки "музыка" нет — используем текущую папку
    if not os.path.isdir(target_dir):
        target_dir = script_dir
        print(f"⚠ Папка 'музыка' не найдена. Используется корневая папка.")

    if not os.path.isdir(target_dir):
        print(f"❌ Папка не найдена: {target_dir}")
        return

    mp3_files = [f for f in os.listdir(target_dir) if f.lower().endswith('.mp3')]
    mp3_files.sort()

    print(f"\nНайдено MP3 файлов: {len(mp3_files)} в папке: {os.path.basename(target_dir)}\n")
    print("=" * 130)
    print(f"{'№':<3} {'Исполнитель':<28} {'Название трека':<35} {'Альбом':<35} {'Трек':<6} {'Жанр':<20}")
    print("=" * 130)

    for idx, fname in enumerate(mp3_files, start=args.track_start):
        filepath = os.path.join(target_dir, fname)
        tag_data = read_id3v1_tag(filepath)
        info = parse_id3v1(tag_data)

        updated = False
        if not info or info.get('track') is None:
            artist = info['artist'] if info else "Unknown Artist"
            title = info['title'] if info else os.path.splitext(fname)[0]
            album = info['album'] if info else "Unknown Album"
            
            new_tag = create_id3v1_tag(artist, title, album, track=idx, genre_id=args.genre)
            if write_id3v1(filepath, new_tag):
                updated = True
                tag_data = read_id3v1_tag(filepath)
                info = parse_id3v1(tag_data)

        track_str = str(info['track']) if info and info['track'] else "-"
        print(f"{idx:<3} {info['artist'][:28]:<28} {info['title'][:35]:<35} "
              f"{info['album'][:35]:<35} {track_str:<6} {info['genre'][:20]:<20}")

        if args.dump and tag_data:
            print("\nHex-дамп тега:")
            print(hex_dump(tag_data))
            print("-" * 90)

    print("=" * 130)
    print(f"Обработка завершена. Обработано файлов: {len(mp3_files)}")


if __name__ == "__main__":
    main()