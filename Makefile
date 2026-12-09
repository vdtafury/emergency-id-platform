.PHONY: up down logs seed test-backend validate-contracts

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

seed:
	python3 data/engineering/generator.py --count 50 --out data/engineering/sample_citizens.json

test-backend:
	cd services/backend && python3 -m pytest -q

validate-contracts:
	python3 -c "import json, glob; [json.load(open(f)) for f in glob.glob('contracts/events/*.json')]; print('Event schemas valid JSON!')"
