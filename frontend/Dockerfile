# --- Stage 1: Build ---
FROM node:20-alpine AS builder

WORKDIR /app

# Копируем только package.json + lock, чтобы кэшировать зависимости
COPY package.json package-lock.json ./

RUN npm ci

# Копируем исходники
COPY . .

# Собираем проект
RUN npm run build

# --- Stage 2: Production ---
FROM nginx:alpine

# Удаляем дефолтный контент nginx
RUN rm -rf /usr/share/nginx/html/*

# Копируем собранные файлы из builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Копируем кастомный nginx.conf (опционально)
# COPY nginx.conf /etc/nginx/conf.d/default.conf

# Экспонируем порт
EXPOSE 80

# Старт nginx
CMD ["nginx", "-g", "daemon off;"]
