proto:
	python -m grpc_tools.protoc -I proto \
		--python_out=room-service \
		--grpc_python_out=room-service \
		proto/room.proto
	python -m grpc_tools.protoc -I proto \
		--python_out=booking-service \
		--grpc_python_out=booking-service \
		proto/room.proto

build:
	docker build -f room-service/Dockerfile  -t sarusman/roombooking-room-service:3.0  .
	docker build -f booking-service/Dockerfile -t sarusman/roombooking-booking-service:2.0 .
	docker build -f frontend/Dockerfile -t sarusman/roombooking-frontend:1.0 .

push:
	docker buildx build --platform linux/amd64,linux/arm64 \
		-f room-service/Dockerfile  -t sarusman/roombooking-room-service:3.0  --push .
	docker buildx build --platform linux/amd64,linux/arm64 \
		-f booking-service/Dockerfile -t sarusman/roombooking-booking-service:2.0 --push .
	docker buildx build --platform linux/amd64,linux/arm64 \
		-f frontend/Dockerfile -t sarusman/roombooking-frontend:1.0 --push .

# Crée ou met à jour le Secret Kubernetes à partir du fichier .env
secret:
	kubectl --context=roombooking create secret generic roombooking-db \
		--from-env-file=.env --dry-run=client -o yaml \
		| kubectl --context=roombooking apply -f -

deploy: secret
	kubectl --context=roombooking apply -k k8s/postgres/
	kubectl --context=roombooking rollout status statefulset/postgres --timeout=180s
	kubectl --context=roombooking apply -f k8s/room-service/
	kubectl --context=roombooking apply -f k8s/booking-service/
	kubectl --context=roombooking apply -f k8s/frontend/

deploy-istio:
	kubectl --context=roombooking apply -f k8s/istio/

up:
	docker compose up --build

# Base PostgreSQL jetable pour les tests (port 5433)
test-db:
	docker run -d --rm --name roombooking-test-db -p 127.0.0.1:5433:5432 \
		-e POSTGRES_PASSWORD=test postgres:17-alpine
	docker exec roombooking-test-db sh -c 'until pg_isready -qh 127.0.0.1; do sleep 1; done; \
		createdb -U postgres rooms_test; createdb -U postgres bookings_test'

test-db-stop:
	docker stop roombooking-test-db

test-room:
	cd room-service && python -m unittest discover -s tests -v

test-booking:
	cd booking-service && python -m unittest discover -s tests -v

test: test-room test-booking

.PHONY: proto build push secret deploy deploy-istio up test-db test-db-stop test test-room test-booking
