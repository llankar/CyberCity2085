"""Cut the five silent 7-second Godot studies into the 24-second radio exchange."""
import argparse
import json
from pathlib import Path
import subprocess

# Frames in the full-length review master, local to each take. End exclusive.
# Enter after Oracle's blink, leave Null before hers and hold Rook's reaction.
TAKES = (
    ("Longshot", 0, 129),
    ("Oracle", 38, 129),
    ("Null", 30, 132),
    ("Wraith-7", 8, 120),
    ("Rook", 26, 168),
)
TAKE_LENGTH = 168


def windows():
    for index, (_, start, stop) in enumerate(TAKES):
        offset = index * TAKE_LENGTH
        yield offset + start, offset + stop


def verify(path: Path, expected: int):
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_entries",
        "stream=codec_type,width,height,r_frame_rate,nb_read_frames", "-of", "json", str(path),
    ])
    streams = json.loads(probe)["streams"]
    if len(streams) != 1 or streams[0] != {
        "codec_type": "video", "width": 1920, "height": 1080,
        "r_frame_rate": "24/1", "nb_read_frames": str(expected),
    }:
        raise ValueError(f"Expected silent 1080p24 master with {expected} frames, found {streams}")


def cut(master: Path, output: Path):
    verify(master, len(TAKES) * TAKE_LENGTH)
    selection = "+".join(f"between(n,{first},{end-1})" for first, end in windows())
    subprocess.run([
        "ffmpeg", "-v", "error", "-n", "-i", str(master),
        "-vf", f"select='{selection}',setpts=N/(24*TB)",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15",
        "-movflags", "+faststart", str(output),
    ], check=True)
    verify(output, sum(end - start for start, end in windows()))


def review_sheet(master: Path, output: Path):
    """Sample the comparison reel once, without rebuilding any agent."""
    if output.suffix.lower() != ".png":
        raise ValueError("Review sheet requires a PNG destination")
    count = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=nb_frames", "-of", "csv=p=0", str(master),
    ], text=True).strip()
    if count != str(len(TAKES) * TAKE_LENGTH):
        raise ValueError("Expected the five-agent comparison MP4")
    # One row per actor. Keep the Arcade reference and clay pose from
    # the speaking frame next to the three colour poses.
    frames = [i * TAKE_LENGTH + n for i in range(len(TAKES)) for n in (24, 81, 131)]
    select = "+".join(f"eq(n,{n})" for n in frames)
    graph = (
        f"select='{select}',crop=1824:592:48:260,scale=912:296,split=3[a][b][c];"
        "[a]select='eq(mod(n,3),1)',crop=296:296:0:0,setpts=N/TB[ref];"
        "[b]crop=296:296:308:0,tile=3x1,setpts=N/TB[poses];"
        "[c]select='eq(mod(n,3),1)',crop=296:296:616:0,setpts=N/TB[clay];"
        f"[ref][poses][clay]hstack=inputs=3,tile=1x{len(TAKES)}"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", str(master),
                    "-filter_complex", graph, "-frames:v", "1", str(output)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-sheet", action="store_true",
                        help="Sample the comparison MP4 into one PNG instead of cutting dialogue")
    parser.add_argument("master", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.review_sheet:
        review_sheet(args.master, args.output)
    else:
        cut(args.master, args.output)
