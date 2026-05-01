FROM alpine:3.20 AS builder

WORKDIR /app
COPY index.html .

FROM nginx:1.27-alpine AS runtime

COPY --from=builder /app/index.html /usr/share/nginx/html/index.html
RUN sed -i 's/listen       80;/listen       3000;/' /etc/nginx/conf.d/default.conf

EXPOSE 3000

HEALTHCHECK --interval=15s --timeout=5s --retries=3 \
  CMD wget -qO- http://localhost:3000/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
