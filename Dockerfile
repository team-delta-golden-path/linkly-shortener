# Starter image for a Linkly service. Replace the app, keep the shape:
# small base, patched packages, non-root user, port 8080, /healthz.
FROM alpine:3.23
# Pull in fixed versions of base packages. Without this, known high findings
# in the base image fail the shared build workflow's scan.
RUN apk upgrade --no-cache
#package that contains httpd
RUN apk add --no-cache busybox-extras 
RUN adduser -D -u 10001 app
COPY app/ /srv/
USER 10001
EXPOSE 8080
CMD ["httpd", "-f", "-p", "8080", "-h", "/srv"]
