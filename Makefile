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
	docker build -f room-service/Dockerfile  -t sarusman/roombooking-room-service:2.0  .
	docker build -f booking-service/Dockerfile -t sarusman/roombooking-booking-service:1.0 .

push:
	docker buildx build --platform linux/amd64,linux/arm64 \
		-f room-service/Dockerfile  -t sarusman/roombooking-room-service:2.0  --push .
	docker buildx build --platform linux/amd64,linux/arm64 \
		-f booking-service/Dockerfile -t sarusman/roombooking-booking-service:1.0 --push .

deploy:
	kubectl --context=roombooking apply -f k8s/room-service/
	kubectl --context=roombooking apply -f k8s/booking-service/

deploy-istio:
	kubectl --context=roombooking apply -f k8s/istio/

test-room:
	cd room-service && python -m unittest discover -s tests -v

test-booking:
	cd booking-service && python -m unittest discover -s tests -v

test: test-room test-booking

.PHONY: proto build push deploy deploy-istio test test-room test-booking
