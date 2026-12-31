.PHONY: collect scrape applied-topics prototype install trust-rate pipeline

DATE ?= $(shell TZ=Asia/Tokyo date +%Y-%m-%d)

install:
	pip install -r requirements.txt

collect:
	python3 scripts/collect.py --date "$$(TZ=Asia/Tokyo date +%Y-%m-%d)"

# v2: 大手HP + GitHub + Zenn + note（許可RSS）
scrape:
	python3 scripts/scrape_collect.py --date "$(DATE)"

applied-topics: scrape
	python3 scripts/applied_topic_picker.py --date "$(DATE)"

trust-rate:
	python3 scripts/trust_rate.py --date "$$(TZ=Asia/Tokyo date +%Y-%m-%d)"

prototype:
	@PORT=$${PORT:-8765} python3 prototype/serve.py

pipeline:
	python3 scripts/run_daily_pipeline.py --date "$(DATE)" --quality-panel-agent

# 一気通貫: 収集 → 記事 → note⑬–⑯（要 CURSOR_API_KEY）
oneclick:
	python3 scripts/run_daily_pipeline.py --date "$(DATE)" --quality-panel-agent --use-scrape --with-applied --with-note