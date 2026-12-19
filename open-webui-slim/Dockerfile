ARG BUILD_FROM
FROM ${BUILD_FROM}

COPY run.sh /run.sh
COPY healthcheck.py /healthcheck.py
RUN chmod a+x /run.sh /healthcheck.py

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD ["python3", "/healthcheck.py"]

CMD [ "/run.sh" ]
