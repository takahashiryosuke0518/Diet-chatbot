# Diet Chatbot based on Gemma 3 (LINE Bot)

<div align="center">

**LINE上で食事/運動の提案を行うチャットボット**

FastAPI と LINE Messaging API をバックエンドに、Gemma 3（Hugging Face Transformers）で献立提案を生成

</div>

---

## 🎬 デモ

実際の動作を確認できます！

<div align="center">

[![Demo (YouTube Shorts)](https://img.youtube.com/vi/cTXMOkd0k_w/hqdefault.jpg)](https://youtube.com/shorts/cTXMOkd0k_w)

**▶️ クリックしてデモ動画を見る**

</div>

---

## 📋 目次

- [できること](#-できること)
- [仕組み](#-仕組み)
- [必要条件](#-必要条件)
- [セットアップ](#-セットアップ)
- [起動方法](#-起動方法)
- [LINE側の設定](#-line側の設定)
- [メッセージコマンド](#-メッセージコマンド)
- [ディレクトリ構成](#-ディレクトリ構成)
- [注意事項](#-注意事項)

---

## ✨ できること

- **初回オンボーディング**  
  性別/身長/体重/年齢/活動量の取得

- **目標摂取量の計算**  
  BMR/PAL/BMI から PFC 目安を算出

- **LLMによる1日分の献立提案**  
  Gemma 3 を使用した栄養バランスの取れた献立

- **軽い運動プランの提案**  
  個別に最適化された運動メニュー

- **会話のリダイレクト**  
  食事/運動以外の話題を適切に誘導

---

## 🔄 仕組み

```
LINE Webhook → /callback → linebot_handler.py → llm.py (Gemma 3)
                                              ↘ exercise.py
```

1. LINE の Webhook が `/callback` に POST
2. `project/linebot_handler.py` が入力を処理
3. `project/llm.py` が Gemma 3 で献立提案を生成
4. `project/exercise.py` が軽い運動メニューを生成

---

## 📦 必要条件

| 項目 | 要件 |
|------|------|
| **Python** | 3.10+ |
| **LINE チャンネル** | `LINE_CHANNEL_ACCESS_TOKEN` と `LINE_CHANNEL_SECRET` |
| **Hugging Face** | Transformers がモデルを取得できる環境 |
| **GPU** | 推奨（`google/gemma-3-12b-it` は大きいため） |

---

## 🚀 セットアップ

### 1. 仮想環境の作成

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux
```

### 2. 依存パッケージのインストール

```bash
pip install fastapi uvicorn line-bot-sdk transformers torch python-dotenv
```

### 3. 環境変数の設定

`.env` ファイルを作成して以下を設定します。

```env
LINE_CHANNEL_ACCESS_TOKEN=your_channel_access_token
LINE_CHANNEL_SECRET=your_channel_secret
MODEL_ID=google/gemma-3-12b-it
MAX_NEW_TOKENS=256
```

---

## ▶️ 起動方法

```bash
uvicorn project.main:app --reload --host 0.0.0.0 --port 8000
```

サーバーが起動したら、`http://localhost:8000` でアクセス可能です。

---

## 🔗 LINE側の設定

### Webhook URL の設定

1. **LINE Developers Console** にアクセス
2. Webhook URL を設定: `https://<your-domain>/callback`
3. **"Use webhook"** を有効化

> **ローカル開発の場合**: ngrok などを使用して外部からアクセス可能にしてください。

---

## 💬 メッセージコマンド

固定コマンド文字列は `project/onboarding.py` の `CMD_*` を参照してください。

| コマンド | 機能 |
|---------|------|
| 体重記録 | 現在の体重を記録 |
| 今日の献立 | 1日分の献立提案を取得 |
| 今日の運動 | パーソナライズされた運動メニュー |

---

## 📂 ディレクトリ構成

```
.
├── README.md
└── project/
    ├── __init__.py          # パッケージ初期化
    ├── main.py              # FastAPI エントリポイント
    ├── linebot_handler.py   # LINE イベント処理
    ├── llm.py               # Gemma 3 連携
    ├── nutrition.py         # 栄養計算/献立プロンプト生成
    ├── exercise.py          # 運動メニュー生成
    ├── onboarding.py        # 初回案内/ユーザー情報収集
    ├── topic_guard.py       # 話題逸脱の制御
    └── settings.py          # 環境変数/設定
```

---

## ⚠️ 注意事項

- ユーザー状態は `USER_STORE` にインメモリで保持され、**再起動で消えます**
- モデルは起動時にロードされるため、**初回起動は時間がかかります**
- モデルを小さくする場合は `MODEL_ID` を変更してください

---
