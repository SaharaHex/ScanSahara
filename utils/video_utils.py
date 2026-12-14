from math import gcd

try:
    import av  # PyAV bundles FFmpeg, so no external binary is required
except ImportError:
    # Video codec inspection is optional; skip it if PyAV is unavailable
    av = None

# FFmpeg reports container duration in microseconds
AV_TIME_BASE = 1_000_000


def _format_duration(seconds):
    # Convert a duration in seconds to HH:MM:SS (or MM:SS) for display
    total_seconds = int(round(seconds))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def extract_video_codec_info(file_path):
    # Return a dictionary describing the video codec/stream, or None when the
    # file is not a readable video or the optional dependency is missing
    if av is None:
        return None

    try:
        with av.open(str(file_path)) as container:
            format_name = getattr(container.format, "name", "") or ""

            # FFmpeg uses 'image2' or '*_pipe' demuxers for still images
            if format_name == "image2" or format_name.endswith("_pipe"):
                return None

            if not container.streams.video:
                return None

            video = container.streams.video[0]
            codec = video.codec_context
            info = {}

            if isinstance(format_name, str) and format_name:
                info["Container"] = format_name

            if getattr(codec, "name", None):
                info["Video Codec"] = codec.name

            long_name = getattr(getattr(codec, "codec", None), "long_name", None)
            if isinstance(long_name, str) and long_name:
                info["Video Codec Name"] = long_name

            if video.width and video.height:
                info["Resolution"] = f"{video.width}x{video.height}"

                divisor = gcd(video.width, video.height)
                aspect_width = video.width // divisor
                aspect_height = video.height // divisor

                common_ratios = {
                    (16, 9): "16:9 Widescreen",
                    (4, 3): "4:3 Standard",
                    (21, 9): "21:9 Ultrawide",
                    (9, 16): "9:16 Portrait",
                }

                ratio = (aspect_width, aspect_height)

                info["Aspect Ratio"] = common_ratios.get(
                    ratio,
                    f"{aspect_width}:{aspect_height}"
                )

            rate = video.average_rate or video.base_rate
            if rate:
                fps = float(rate)
                if fps > 0:
                    info["Frame Rate"] = f"{fps:.2f} fps"

            duration = getattr(container, "duration", None)
            if isinstance(duration, int) and duration > 0:
                info["Duration"] = _format_duration(duration / AV_TIME_BASE)

            if container.streams.audio:
                audio_stream = container.streams.audio[0]
                audio_codec = getattr(audio_stream.codec_context, "name", None)
                if audio_codec:
                    info["Audio Codec"] = audio_codec.upper()

                channels = getattr(audio_stream.codec_context, "channels", None)
                if channels:
                    channel_names = {
                        1: "Mono",
                        2: "Stereo",
                        6: "5.1",
                        8: "7.1",
                    }

                    info["Audio Channels"] = channel_names.get(
                        channels,
                        f"{channels} Channels"
                    )

                sample_rate = getattr(audio_stream.codec_context, "sample_rate", None)
                if sample_rate:
                    info["Sample Rate"] = f"{sample_rate:,} Hz"

            return info or None
    except Exception:
        # Unreadable/unsupported files should not break metadata extraction
        return None
