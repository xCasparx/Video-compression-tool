import os
import subprocess
import json
import ffmpeg
from pathlib import Path

class VideoProcessor:
    def __init__(self):
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v']
        
    def get_video_info(self, input_path):
        """獲取視頻信息"""
        try:
            probe = ffmpeg.probe(input_path)
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
            
            info = {
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'bitrate': int(probe['format']['bit_rate']),
                'format_name': probe['format']['format_name']
            }
            
            if video_stream:
                info.update({
                    'width': int(video_stream['width']),
                    'height': int(video_stream['height']),
                    'video_codec': video_stream['codec_name'],
                    'fps': eval(video_stream['r_frame_rate']),
                    'video_bitrate': int(video_stream.get('bit_rate', 0)) if video_stream.get('bit_rate') else None
                })
            
            if audio_stream:
                info.update({
                    'audio_codec': audio_stream['codec_name'],
                    'audio_bitrate': int(audio_stream.get('bit_rate', 0)) if audio_stream.get('bit_rate') else None,
                    'sample_rate': int(audio_stream['sample_rate'])
                })
                
            return info
        except Exception as e:
            raise Exception(f"無法獲取視頻信息: {str(e)}")
    
    def compress_video(self, input_path, output_path, compression_level='balanced', progress_callback=None):
        """
        壓縮視頻，重點保持畫質
        compression_level: 'fast', 'balanced', 'high_quality'
        """
        try:
            # 獲取原始視頻信息
            info = self.get_video_info(input_path)
            
            # 根據壓縮級別和視頻特性智能選擇參數
            if compression_level == 'fast':
                # 快速壓縮：使用H.264，中等質量
                video_codec = 'libx264'
                crf = '23'
                preset = 'fast'
                audio_codec = 'aac'
                audio_bitrate = '128k'
                additional_params = {
                    'profile:v': 'high',
                    'level': '4.0'
                }
            elif compression_level == 'balanced':
                # 平衡模式：H.264，良好的質量與大小平衡
                video_codec = 'libx264'
                crf = '20'
                preset = 'medium'
                audio_codec = 'aac'
                audio_bitrate = '128k'
                additional_params = {
                    'profile:v': 'high',
                    'level': '4.1',
                    'movflags': '+faststart'  # 優化網絡播放
                }
            else:  # high_quality
                # 高質量：優先使用H.265，最佳質量
                video_codec = 'libx265'
                crf = '18'
                preset = 'slow'
                audio_codec = 'aac'
                audio_bitrate = '192k'
                additional_params = {
                    'profile:v': 'main',
                    'movflags': '+faststart'
                }
            
            # 根據分辨率調整CRF值
            width = info.get('width', 0)
            height = info.get('height', 0)
            
            if width >= 3840 or height >= 2160:  # 4K
                crf = str(int(crf) - 2)  # 4K需要更低的CRF保持質量
            elif width <= 1280 and height <= 720:  # 720p或更低
                crf = str(int(crf) + 1)  # 低分辨率可以用稍高的CRF
            
            # 構建FFmpeg命令
            input_stream = ffmpeg.input(input_path)
            
            # 基本視頻參數
            video_args = {
                'vcodec': video_codec,
                'crf': crf,
                'preset': preset,
                'pix_fmt': 'yuv420p'
            }
            
            # 添加額外參數
            video_args.update(additional_params)
            
            # 音頻參數
            audio_args = {
                'acodec': audio_codec,
                'ab': audio_bitrate
            }
            
            # H.265特殊優化
            if video_codec == 'libx265':
                # 使用更高效的H.265參數
                x265_params = [
                    'log-level=error',
                    'no-scenecut',  # 禁用場景切換檢測以提高一致性
                    'bframes=4',    # 使用B幀提高壓縮效率
                    'b-adapt=2',    # 自適應B幀
                    'rd=3'          # 更好的率失真優化
                ]
                video_args['x265-params'] = ':'.join(x265_params)
            else:
                # H.264優化參數
                video_args.update({
                    'bf': '3',      # B幀數量
                    'g': '250',     # GOP大小
                    'keyint_min': '25'
                })
            
            # 創建輸出流
            output_stream = ffmpeg.output(
                input_stream,
                output_path,
                **video_args,
                **audio_args
            )
            
            # 執行壓縮
            ffmpeg.run(output_stream, overwrite_output=True, quiet=True)
            
            # 獲取壓縮後的信息
            compressed_info = self.get_video_info(output_path)
            
            # 計算壓縮比和質量指標
            compression_ratio = (1 - compressed_info['size'] / info['size']) * 100
            
            # 計算比特率減少比例
            original_bitrate = info.get('bitrate', 0)
            compressed_bitrate = compressed_info.get('bitrate', 0)
            bitrate_reduction = 0
            if original_bitrate > 0:
                bitrate_reduction = (1 - compressed_bitrate / original_bitrate) * 100
            
            return {
                'success': True,
                'original_size': info['size'],
                'compressed_size': compressed_info['size'],
                'compression_ratio': round(compression_ratio, 2),
                'bitrate_reduction': round(bitrate_reduction, 2),
                'original_info': info,
                'compressed_info': compressed_info,
                'codec_used': video_codec,
                'crf_used': crf
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def is_supported_format(self, filename):
        """檢查文件格式是否支持"""
        return Path(filename).suffix.lower() in self.supported_formats
    
    def get_optimal_settings(self, video_info):
        """根據視頻信息推薦最佳壓縮設置"""
        recommendations = {}
        
        # 根據分辨率推薦
        width = video_info.get('width', 0)
        height = video_info.get('height', 0)
        
        if width >= 3840 or height >= 2160:  # 4K
            recommendations['level'] = 'high_quality'
            recommendations['reason'] = '4K視頻建議使用高質量模式以保持細節'
        elif width >= 1920 or height >= 1080:  # 1080p
            recommendations['level'] = 'balanced'
            recommendations['reason'] = '1080p視頻適合使用平衡模式'
        else:  # 720p或更低
            recommendations['level'] = 'fast'
            recommendations['reason'] = '較低分辨率視頻可以使用快速模式'
        
        # 根據文件大小推薦
        size_mb = video_info.get('size', 0) / (1024 * 1024)
        if size_mb > 500:  # 大於500MB
            recommendations['priority'] = 'size_reduction'
            recommendations['note'] = '文件較大，建議優先減小文件大小'
        else:
            recommendations['priority'] = 'quality_preservation'
            recommendations['note'] = '文件大小適中，建議優先保持質量'
        
        return recommendations