.PHONY: install start stop

install:
	python3 -m venv venv
	venv/bin/pip install -r requirements.txt

start:
	@echo "Starting camera.py and sna.py..."
	@bash -c 'source venv/bin/activate && if [ -f .env ]; then source .env; fi && ( python camera.py >> camera.log 2>&1 & echo $$! > camera.pid ) && ( python sna.py >> snap.log 2>&1 & echo $$! > sna.pid )'

stop:
	@echo "Stopping camera.py and sna.py..."
	-@if [ -f camera.pid ]; then kill -9 `cat camera.pid` && rm camera.pid; fi
	-@if [ -f sna.pid ]; then kill -9 `cat sna.pid` && rm sna.pid; fi

snap:
	@echo "Sending save request to camera server..."
	@bash -c 'printf "save" | nc localhost 12345'
