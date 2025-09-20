#!/usr/bin/env python3
"""
視頻壓縮工具演示腳本
展示應用程式的核心功能
"""

import os
import subprocess
import time
from video_processor import VideoProcessor

def create_demo_video():
    """創建一個演示視頻"""
    print("🎬 創建演示視頻...")
    
    # 創建一個更大的測試視頻來展示壓縮效果
    cmd = [
        'ffmpeg', '-f', 'lavfi', '-i', 'testsrc=duration=30:size=1920x1080:rate=30',
        '-f', 'lavfi', '-i', 'sine=frequency=1000:duration=30',
        '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18',
        '-c:a', 'aac', '-b:a', '192k',
        '-t', '30', '-y', 'demo_input.mp4'
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        size = os.path.getsize('demo_input.mp4')
        print(f"✅ 演示視頻已創建: demo_input.mp4 ({size/1024/1024:.2f} MB)")
        return 'demo_input.mp4'
    except subprocess.CalledProcessError as e:
        print(f"❌ 創建演示視頻失敗: {e}")
        return None

def demo_compression():
    """演示壓縮功能"""
    print("\n" + "="*60)
    print("🚀 智能視頻壓縮工具演示")
    print("="*60)
    
    # 創建演示視頻
    input_video = create_demo_video()
    if not input_video:
        return
    
    processor = VideoProcessor()
    
    # 獲取原始視頻信息
    print("\n📊 分析原始視頻...")
    original_info = processor.get_video_info(input_video)
    
    print(f"分辨率: {original_info['width']}x{original_info['height']}")
    print(f"時長: {original_info['duration']:.1f} 秒")
    print(f"文件大小: {original_info['size']/1024/1024:.2f} MB")
    print(f"比特率: {original_info['bitrate']/1000000:.2f} Mbps")
    print(f"視頻編碼: {original_info['video_codec']}")
    print(f"音頻編碼: {original_info['audio_codec']}")
    
    # 獲取推薦設置
    recommendations = processor.get_optimal_settings(original_info)
    print(f"\n💡 推薦設置: {recommendations['level']}")
    print(f"原因: {recommendations['reason']}")
    
    # 測試三種壓縮模式
    modes = [
        ('fast', '🚀 快速模式'),
        ('balanced', '⚖️ 平衡模式'),
        ('high_quality', '🎨 高質量模式')
    ]
    
    results = []
    
    for mode, description in modes:
        print(f"\n{description} 壓縮中...")
        output_file = f"demo_output_{mode}.mp4"
        
        start_time = time.time()
        result = processor.compress_video(input_video, output_file, mode)
        end_time = time.time()
        
        if result['success']:
            processing_time = end_time - start_time
            results.append({
                'mode': mode,
                'description': description,
                'result': result,
                'time': processing_time,
                'output_file': output_file
            })
            
            print(f"✅ 壓縮完成!")
            print(f"   處理時間: {processing_time:.1f} 秒")
            print(f"   壓縮比: {result['compression_ratio']:.1f}%")
            print(f"   文件大小: {result['compressed_size']/1024/1024:.2f} MB")
            print(f"   使用編碼器: {result['codec_used']}")
        else:
            print(f"❌ 壓縮失敗: {result['error']}")
    
    # 顯示對比結果
    print("\n" + "="*60)
    print("📈 壓縮結果對比")
    print("="*60)
    
    print(f"{'模式':<15} {'大小(MB)':<10} {'壓縮比':<10} {'時間(秒)':<10} {'編碼器':<10}")
    print("-" * 60)
    
    original_size_mb = original_info['size'] / 1024 / 1024
    print(f"{'原始視頻':<15} {original_size_mb:<10.2f} {'-':<10} {'-':<10} {original_info['video_codec']:<10}")
    
    for r in results:
        compressed_size_mb = r['result']['compressed_size'] / 1024 / 1024
        print(f"{r['mode']:<15} {compressed_size_mb:<10.2f} {r['result']['compression_ratio']:<10.1f}% {r['time']:<10.1f} {r['result']['codec_used']:<10}")
    
    # 推薦最佳選擇
    if results:
        best_compression = max(results, key=lambda x: x['result']['compression_ratio'])
        fastest = min(results, key=lambda x: x['time'])
        
        print(f"\n🏆 最佳壓縮比: {best_compression['description']} ({best_compression['result']['compression_ratio']:.1f}%)")
        print(f"⚡ 最快處理: {fastest['description']} ({fastest['time']:.1f} 秒)")
    
    # 清理文件
    print(f"\n🧹 清理演示文件...")
    files_to_remove = [input_video] + [r['output_file'] for r in results]
    for file in files_to_remove:
        if os.path.exists(file):
            os.remove(file)
            print(f"   已刪除: {file}")
    
    print("\n✨ 演示完成!")
    print("\n要使用 Web 界面，請運行:")
    print("   python app.py")
    print("   然後訪問: http://localhost:8080")

if __name__ == "__main__":
    demo_compression()