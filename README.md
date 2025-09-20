# 智能視頻壓縮工具

一個基於 Python Flask 和 FFmpeg 的智能視頻壓縮應用程式，專注於在保持畫質的前提下有效減少視頻文件大小。

## 特色功能

### 🎯 智能壓縮策略
- **不以減少畫質為主要手段**：使用先進的編碼技術和參數優化
- **自適應參數調整**：根據視頻分辨率和特性自動調整壓縮參數
- **多級壓縮選項**：快速、平衡、高質量三種模式

### 🔧 技術優勢
- **H.264/H.265 編碼器**：使用最新的視頻編碼標準
- **CRF 質量控制**：恆定質量因子確保畫質一致性
- **智能比特率管理**：根據內容複雜度動態調整
- **音頻優化**：AAC 編碼，保持音質同時減少大小

### 💡 壓縮原理
1. **編碼器升級**：從舊格式轉換到更高效的 H.264/H.265
2. **參數優化**：使用最佳的編碼預設和配置
3. **冗餘數據清理**：移除不必要的元數據
4. **網絡優化**：添加 faststart 標記，優化在線播放

## 支持格式

**輸入格式**：MP4, AVI, MOV, MKV, WMV, FLV, WebM, M4V
**輸出格式**：MP4 (H.264/H.265 + AAC)

## 安裝和使用

### 系統要求
- Python 3.7+
- FFmpeg (支持 libx264 和 libx265)

### 安裝步驟

1. 克隆倉庫：
```bash
git clone <repository-url>
cd Video-compression-tool
```

2. 安裝依賴：
```bash
pip install -r requirements.txt
```

3. 確保 FFmpeg 已安裝：
```bash
ffmpeg -version
```

4. 運行測試（可選）：
```bash
python test_app.py
```

5. 啟動應用程式：
```bash
python app.py
```

6. 在瀏覽器中訪問：
```
http://localhost:12000
```

## 使用指南

### 基本流程
1. **上傳視頻**：拖拽或點擊選擇視頻文件（最大 500MB）
2. **查看信息**：系統自動分析視頻並顯示詳細信息
3. **選擇模式**：根據需求選擇壓縮級別
4. **開始壓縮**：點擊開始，系統後台處理
5. **下載結果**：壓縮完成後下載新文件

### 壓縮模式說明

#### 🚀 快速模式
- **適用場景**：需要快速處理，對質量要求不是最高
- **技術參數**：H.264, CRF 23, fast preset
- **處理速度**：最快
- **壓縮效果**：中等

#### ⚖️ 平衡模式（推薦）
- **適用場景**：日常使用，質量與速度兼顧
- **技術參數**：H.264, CRF 20, medium preset
- **處理速度**：中等
- **壓縮效果**：良好

#### 🎨 高質量模式
- **適用場景**：專業用途，追求最佳畫質
- **技術參數**：H.265, CRF 18, slow preset
- **處理速度**：較慢
- **壓縮效果**：最佳

## 技術架構

### 後端 (Python Flask)
- **視頻處理**：`video_processor.py` - 核心壓縮邏輯
- **Web 服務**：`app.py` - RESTful API 和文件管理
- **任務管理**：異步處理，實時狀態更新

### 前端 (HTML5 + JavaScript)
- **響應式設計**：Bootstrap 5 框架
- **拖拽上傳**：HTML5 File API
- **實時進度**：Ajax 輪詢狀態更新
- **用戶體驗**：直觀的界面和反饋

### 核心技術
- **FFmpeg**：世界領先的多媒體處理框架
- **ffmpeg-python**：Python FFmpeg 綁定
- **Flask**：輕量級 Web 框架

## API 接口

### POST /upload
上傳視頻文件並獲取基本信息

### POST /compress
開始壓縮任務

### GET /status/{task_id}
查詢處理狀態

### GET /download/{task_id}
下載壓縮後的文件

### DELETE /cleanup/{task_id}
清理臨時文件

## 性能優化

### 智能參數調整
- **4K 視頻**：自動降低 CRF 值保持質量
- **720p 及以下**：適當提高 CRF 值減少大小
- **高比特率視頻**：優先壓縮比特率而非分辨率

### 編碼優化
- **H.265 參數**：no-scenecut, bframes=4, b-adapt=2, rd=3
- **H.264 參數**：bf=3, g=250, keyint_min=25
- **音頻處理**：AAC 編碼，智能比特率選擇

## 注意事項

1. **文件大小限制**：單個文件最大 500MB
2. **處理時間**：取決於文件大小和選擇的質量模式
3. **臨時文件**：系統會自動清理處理過程中的臨時文件
4. **瀏覽器兼容性**：建議使用現代瀏覽器（Chrome, Firefox, Safari, Edge）

## 故障排除

### 常見問題

**Q: 上傳失敗**
A: 檢查文件格式是否支持，文件大小是否超過限制

**Q: 壓縮失敗**
A: 確保 FFmpeg 正確安裝並支持所需的編碼器

**Q: 處理速度慢**
A: 嘗試使用快速模式，或檢查系統資源使用情況

**Q: 壓縮後文件更大**
A: 可能原視頻已經高度壓縮，嘗試不同的壓縮模式

## 開發和貢獻

### 開發環境設置
```bash
# 創建虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安裝開發依賴
pip install -r requirements.txt

# 運行測試
python test_app.py
```

### 項目結構
```
Video-compression-tool/
├── app.py                 # Flask 主應用
├── video_processor.py     # 視頻處理核心
├── requirements.txt       # Python 依賴
├── test_app.py           # 測試腳本
├── templates/
│   └── index.html        # 主頁模板
├── uploads/              # 上傳文件目錄
├── outputs/              # 輸出文件目錄
└── static/               # 靜態資源目錄
```

## 許可證

本項目採用 MIT 許可證。詳見 LICENSE 文件。

## 更新日誌

### v1.0.0
- 初始版本發布
- 支持 H.264/H.265 壓縮
- Web 界面和 API
- 三種壓縮模式
- 智能參數調整