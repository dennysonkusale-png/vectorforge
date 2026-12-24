# VectorForge — common commands
.PHONY: help install run test prototype clean

help:
	@echo "make install    install live-app dependencies"
	@echo "make run        start the live app (mock mode unless LLM_API_KEY is set)"
	@echo "make test       run the engine x format end-to-end checks"
	@echo "make prototype  open the static prototype in a browser"

install:
	cd live-app && python3 -m pip install -r requirements.txt

run:
	cd live-app && python3 server.py

test:
	cd live-app && python3 test_live.py

prototype:
	@echo "Opening prototype/index.html ..."
	@python3 -c "import webbrowser,os; webbrowser.open('file://'+os.path.abspath('prototype/index.html'))"

clean:
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
	find . -name '*.pyc' -delete
