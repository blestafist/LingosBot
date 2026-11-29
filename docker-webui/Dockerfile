FROM alpine:3.22
RUN apk add --no-cache ca-certificates \
    && addgroup -S webui && adduser -S -G webui webui \
    && mkdir /data && chown webui:webui /data
ARG TARGETARCH
# The release-artifacts context contains the verified binaries built by this workflow.
COPY --from=release-artifacts /release/$TARGETARCH/webui /usr/local/bin/webui
COPY --from=release-artifacts /release/$TARGETARCH/lingosbot /release/$TARGETARCH/worker-release.json /usr/local/share/lingosbot/
RUN ln -s /usr/local/share/lingosbot/lingosbot /usr/local/bin/lingosbot
VOLUME /data
WORKDIR /data
USER webui
ARG RELEASE_VERSION
ENV DB_PATH=/data/webui.db LISTEN=:8080 COOKIE_SECURE=1 RELEASE_VERSION=$RELEASE_VERSION
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/webui"]
