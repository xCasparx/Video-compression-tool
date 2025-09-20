import os
import uuid
import threading
from flask import Flask, request, jsonify, render_template, send_file, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename
from video_processor import VideoProcessor
import time
from pathlib import Path

app = Flask(__name__)
CORS(app)

# 配置
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['SECRET_KEY'] = 'your-secret-key-here'

# 創建必要的目錄
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)

# 全局變量來跟蹤處理狀態
processing_status = {}
video_processor = VideoProcessor()

def allowed_file(filename):
    return video_processor.is_supported_format(filename)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': '沒有選擇文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '沒有選擇文件'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': '不支持的文件格式'}), 400
    
    # 生成唯一的任務ID
    task_id = str(uuid.uuid4())
    
    # 保存上傳的文件
    filename = secure_filename(file.filename)
    file_extension = Path(filename).suffix
    input_filename = f"{task_id}_input{file_extension}"
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_filename)
    file.save(input_path)
    
    try:
        # 獲取視頻信息
        video_info = video_processor.get_video_info(input_path)
        
        # 獲取推薦設置
        recommendations = video_processor.get_optimal_settings(video_info)
        
        # 初始化處理狀態
        processing_status[task_id] = {
            'status': 'uploaded',
            'progress': 0,
            'input_path': input_path,
            'video_info': video_info,
            'recommendations': recommendations,
            'original_filename': filename
        }
        
        return jsonify({
            'task_id': task_id,
            'video_info': video_info,
            'recommendations': recommendations,
            'message': '文件上傳成功'
        })
        
    except Exception as e:
        # 清理上傳的文件
        if os.path.exists(input_path):
            os.remove(input_path)
        return jsonify({'error': f'處理文件時出錯: {str(e)}'}), 500

@app.route('/compress', methods=['POST'])
def compress_video():
    data = request.get_json()
    task_id = data.get('task_id')
    compression_level = data.get('compression_level', 'balanced')
    
    if not task_id or task_id not in processing_status:
        return jsonify({'error': '無效的任務ID'}), 400
    
    if processing_status[task_id]['status'] == 'processing':
        return jsonify({'error': '任務正在處理中'}), 400
    
    # 開始壓縮處理
    def process_video():
        try:
            processing_status[task_id]['status'] = 'processing'
            processing_status[task_id]['progress'] = 0
            
            input_path = processing_status[task_id]['input_path']
            original_filename = processing_status[task_id]['original_filename']
            
            # 生成輸出文件名
            file_stem = Path(original_filename).stem
            output_filename = f"{task_id}_compressed_{file_stem}.mp4"
            output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
            
            # 執行壓縮
            result = video_processor.compress_video(
                input_path, 
                output_path, 
                compression_level
            )
            
            if result['success']:
                processing_status[task_id].update({
                    'status': 'completed',
                    'progress': 100,
                    'output_path': output_path,
                    'output_filename': output_filename,
                    'result': result
                })
            else:
                processing_status[task_id].update({
                    'status': 'error',
                    'error': result['error']
                })
                
        except Exception as e:
            processing_status[task_id].update({
                'status': 'error',
                'error': str(e)
            })
    
    # 在後台線程中處理
    thread = threading.Thread(target=process_video)
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': '開始壓縮處理', 'task_id': task_id})

@app.route('/status/<task_id>')
def get_status(task_id):
    if task_id not in processing_status:
        return jsonify({'error': '任務不存在'}), 404
    
    status = processing_status[task_id].copy()
    
    # 不返回文件路徑等敏感信息
    if 'input_path' in status:
        del status['input_path']
    if 'output_path' in status:
        del status['output_path']
    
    return jsonify(status)

@app.route('/download/<task_id>')
def download_file(task_id):
    if task_id not in processing_status:
        return jsonify({'error': '任務不存在'}), 404
    
    status = processing_status[task_id]
    if status['status'] != 'completed':
        return jsonify({'error': '文件尚未準備好'}), 400
    
    output_path = status['output_path']
    if not os.path.exists(output_path):
        return jsonify({'error': '文件不存在'}), 404
    
    return send_file(
        output_path,
        as_attachment=True,
        download_name=status['output_filename']
    )

@app.route('/cleanup/<task_id>', methods=['DELETE'])
def cleanup_files(task_id):
    if task_id not in processing_status:
        return jsonify({'error': '任務不存在'}), 404
    
    status = processing_status[task_id]
    
    # 清理文件
    if 'input_path' in status and os.path.exists(status['input_path']):
        os.remove(status['input_path'])
    
    if 'output_path' in status and os.path.exists(status['output_path']):
        os.remove(status['output_path'])
    
    # 從狀態中移除
    del processing_status[task_id]
    
    return jsonify({'message': '文件已清理'})

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': '文件太大，最大支持500MB'}), 413

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)