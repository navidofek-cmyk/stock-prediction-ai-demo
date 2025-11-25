# C++ Client Dockerfile - Multi-stage build
FROM ubuntu:22.04 as builder

# Avoid interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \
    g++ \
    cmake \
    libcurl4-openssl-dev \
    libboost-all-dev \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Download Crow header
RUN wget https://github.com/CrowCpp/Crow/releases/download/v1.0%2B5/crow_all.h -O crow_all.h

# Copy source files
COPY main.cpp .
COPY logger.hpp .
COPY http_client.hpp .
COPY CMakeLists.txt .

# Build the application
RUN mkdir build && cd build && \
    cmake .. && \
    cmake --build . --config Release

# Runtime stage
FROM ubuntu:22.04

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libcurl4 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy binary from builder
COPY --from=builder /app/build/stock_client /app/stock_client

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Run the application
CMD ["./stock_client"]
