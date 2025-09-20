#!/usr/bin/env python3
"""
測試視頻壓縮應用程式的基本功能
"""

import os
import sys
import subprocess
from video_processor import VideoProcessor

def create_test_video():
    """創建一個測試視頻文件"""
    test_video_path = "test_video.mp4"
    
    # 使用FFmpeg創建一個簡單的測試視頻
    cmd = [
        'ffmpeg', '-f', 'lavfi', '-i', 'testsrc=duration=10:size=1280x720:rate=30',
        '-f', 'lavfi', '-i', 'sine=frequency=1000:duration=10',
        '-c:v', 'libx264', '-c:a', 'aac', '-t', '10',
        '-y', test_video_path
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✓ 測試視頻已創建: {test_video_path}")
        return test_video_path
    except subprocess.CalledProcessError as e:
        print(f"✗ 創建測試視頻失敗: {e}")
        return None

def test_video_processor():
    """測試視頻處理器"""
    print("開始測試視頻處理器...")
    
    # 創建測試視頻
    test_video = create_test_video()
    if not test_video:
        return False
    
    try:
        processor = VideoProcessor()
        
        # 測試視頻信息獲取
        print("測試視頻信息獲取...")
        info = processor.get_video_info(test_video)
        print(f"✓ 視頻信息: {info['width']}x{info['height']}, {info['duration']:.1f}秒, {info['size']/1024/1024:.2f}MB")
        
        # 測試推薦設置
        recommendations = processor.get_optimal_settings(info)
        print(f"✓ 推薦設置: {recommendations['level']} - {recommendations['reason']}")
        
        # 測試壓縮功能
        print("測試視頻壓縮...")
        output_path = "test_compressed.mp4"
        
        result = processor.compress_video(test_video, output_path, 'balanced')
        
        if result['success']:
            print(f"✓ 壓縮成功!")
            print(f"  原始大小: {result['original_size']/1024/1024:.2f}MB")
            print(f"  壓縮後大小: {result['compressed_size']/1024/1024:.2f}MB")
            print(f"  壓縮比: {result['compression_ratio']:.1f}%")
            print(f"  使用編碼器: {result['codec_used']}")
            print(f"  CRF值: {result['crf_used']}")
            
            # 清理測試文件
            os.remove(test_video)
            os.remove(output_path)
            print("✓ 測試文件已清理")
            
            return True
        else:
            print(f"✗ 壓縮失敗: {result['error']}")
            return False
            
    except Exception as e:
        print(f"✗ 測試過程中出錯: {e}")
        return False

def test_flask_app():
    """測試Flask應用程式是否可以啟動"""
    print("測試Flask應用程式...")
    
    try:
        # 導入應用程式模塊
        import app
        print("✓ Flask應用程式模塊導入成功")
        
        # 檢查必要的目錄是否存在
        required_dirs = ['uploads', 'outputs', 'templates', 'static']
        for dir_name in required_dirs:
            if os.path.exists(dir_name):
                print(f"✓ 目錄 {dir_name} 存在")
            else:
                print(f"✗ 目錄 {dir_name} 不存在")
                return False
        
        # 檢查模板文件
        if os.path.exists('templates/index.html'):
            print("✓ 主頁模板存在")
        else:
            print("✗ 主頁模板不存在")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Flask應用程式測試失敗: {e}")
        return False

def main():
    """主測試函數"""
    print("=== 視頻壓縮應用程式測試 ===\n")
    
    # 檢查FFmpeg是否可用
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ FFmpeg 可用")
        else:
            print("✗ FFmpeg 不可用")
            return False
    except FileNotFoundError:
        print("✗ FFmpeg 未安裝")
        return False
    
    # 測試視頻處理器
    if not test_video_processor():
        print("\n✗ 視頻處理器測試失敗")
        return False
    
    print("\n" + "="*50)
    
    # 測試Flask應用程式
    if not test_flask_app():
        print("\n✗ Flask應用程式測試失敗")
        return False
    
    print("\n" + "="*50)
    print("✓ 所有測試通過！應用程式準備就緒。")
    print("\n要啟動應用程式，請運行:")
    print("python app.py")
    print("\n然後在瀏覽器中訪問: http://localhost:12000")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)