# Project Overview

Google Agent Development Kit (ADK)を使用したマルチエージェントのデモプロジェクト

- Pythonのパッケージ管理：uv

# Build & Test Commands

- 静的解析・自動修正: `uv run ruff check --fix`
- 自動フォーマット: `uv run ruff format`
- 型チェック: `uv run pyright`

# Code Style Guidelines

- 言語：日本語
- 可能な限り副作用のない純粋関数として実装すること
- パッケージは、最新のメジャーバージョンを使用すること
- 定数は大文字のスネークケース（例: MAX_COUNT）で命名すること

# Testing Instructions

- テストコードは不要

# Git Workflow

- コミットタイトルは日本語で記述すること
- コミットメッセージは不要
- Conventional Commitsの形式に従うこと

# Boundaries

- なし