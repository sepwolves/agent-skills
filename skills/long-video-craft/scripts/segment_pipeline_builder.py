# -*- coding: utf-8 -*-
"""
long-video-craft: Segment-based Long Video Rendering Pipeline
------------------------------------------------------------
Automates:
1. Parsing master AV shot plan (JSON or MD)
2. Mapping shots to local assets (images, video clips, generated slides)
3. Proportional shot duration adjustment to strictly match chapter audio durations
4. Slicing long videos into manageable segments (Parts)
5. Hardware-accelerated rendering for each segment with ASS/SRT subtitles
6. Lossless concat-copy merging of all segments into the final Master 1080p/4K video
"""

import os
import sys
import json
import subprocess
import shutil

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def get_media_duration(file_path):
    """Get accurate media duration in seconds via ffprobe."""
    if not os.path.exists(file_path):
        return 0.0
    cmd = [
        'ffprobe', '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'json', file_path
    ]
    try:
        res = subprocess.check_output(cmd)
        return float(json.loads(res)['format']['duration'])
    except Exception as e:
        print(f"[Warning] Failed to probe duration for {file_path}: {e}")
        return 0.0

def build_ffconcat_file(shots, output_txt_path, target_total_duration):
    """
    Build an ffconcat list where shots are stretched or looped proportionally
    to strictly match the target chapter audio duration.
    """
    plan_total = sum(s.get('dur', 3.0) for s in shots)
    if plan_total <= 0:
        ratio = 1.0
    else:
        ratio = target_total_duration / plan_total
        
    lines = ["ffconcat version 1.0\n"]
    for s in shots:
        path = s['file_path'].replace('\\', '/')
        dur = s.get('dur', 3.0) * ratio
        lines.append(f"file '{path}'\n")
        lines.append(f"duration {dur:.3f}\n")
        
    # ffconcat quirk: the last file should be specified twice to ensure last duration is respected
    if shots:
        last_path = shots[-1]['file_path'].replace('\\', '/')
        lines.append(f"file '{last_path}'\n")
        
    with open(output_txt_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    return True

def detect_best_encoder():
    """Detect hardware encoder availability (NVIDIA NVENC, Windows MediaFoundation, or libx264)."""
    try:
        res = subprocess.check_output(['ffmpeg', '-encoders'], stderr=subprocess.STDOUT).decode('utf-8', errors='ignore')
        if 'h264_nvenc' in res:
            return 'h264_nvenc', ['-preset', 'p4', '-b:v', '9000k']
        elif 'h264_mf' in res:
            return 'h264_mf', ['-b:v', '9000k']
    except Exception:
        pass
    return 'libx264', ['-preset', 'medium', '-crf', '18']

def render_segment(concat_txt, audio_path, subtitle_ass, output_mp4, duration=None):
    """Render a single segment using hardware acceleration and burn-in ASS subtitles."""
    encoder, enc_args = detect_best_encoder()
    print(f"[*] Rendering segment: {output_mp4} using encoder: {encoder}")
    
    cmd = [
        'ffmpeg', '-y',
        '-f', 'concat', '-safe', '0', '-i', concat_txt,
        '-i', audio_path,
    ]
    
    # Video filters: scale to 1920x1080, set SAR, and optionally burn ASS subtitle
    vf_chain = ["scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1"]
    if subtitle_ass and os.path.exists(subtitle_ass):
        # Escape path for FFmpeg subtitles filter
        clean_ass = subtitle_ass.replace('\\', '/').replace(':', '\\:')
        vf_chain.append(f"ass='{clean_ass}'")
        
    cmd += ['-vf', ','.join(vf_chain)]
    cmd += ['-c:v', encoder] + enc_args
    cmd += ['-c:a', 'aac', '-b:a', '320k', '-ar', '44100']
    cmd += ['-shortest']
    if duration:
        cmd += ['-t', f"{duration:.3f}"]
    cmd += [output_mp4]
    
    subprocess.check_call(cmd)
    print(f"[+] Segment successfully rendered: {output_mp4}")

def concat_all_segments(segment_files, final_master_output):
    """Losslessly stitch all rendered segments together with ffmpeg concat-copy."""
    list_path = "temp_render_segments_list.txt"
    with open(list_path, 'w', encoding='utf-8') as f:
        for seg in segment_files:
            clean = seg.replace('\\', '/')
            f.write(f"file '{clean}'\n")
            
    print(f"[*] Stitching {len(segment_files)} segments into Master: {final_master_output}...")
    cmd = [
        'ffmpeg', '-y',
        '-f', 'concat', '-safe', '0', '-i', list_path,
        '-c', 'copy',
        final_master_output
    ]
    subprocess.check_call(cmd)
    if os.path.exists(list_path):
        os.remove(list_path)
    print(f"[SUCCESS] Master video created: {final_master_output}")

if __name__ == '__main__':
    print("long-video-craft segment pipeline engine ready.")
