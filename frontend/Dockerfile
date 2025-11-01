# --- Stage 1: Build ---
FROM node:20-alpine AS builder

WORKDIR /app

# Подключаем build args
ARG VITE_BACKEND_URL
ARG VITE_BOT_SERVER
ARG VITE_BOT_URL

# Прокидываем их как ENV — Vite их увидит
ENV VITE_BACKEND_URL=${VITE_BACKEND_URL}
ENV VITE_BOT_SERVER=${VITE_BOT_SERVER}
ENV VITE_BOT_URL=${VITE_BOT_URL}

COPY package*.json ./
RUN npm ci

COPY . .

# Лог для проверки — выведет окружение при сборке
RUN echo "Building with:" && env | grep VITE_

RUN npm run build

# --- Stage 2: Production ---
FROM nginx:alpine

RUN rm -rf /usr/share/nginx/html/*
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
