ARG BUILD_FROM
FROM ${BUILD_FROM}

COPY run.sh /run.sh
COPY healthcheck.py /healthcheck.py
COPY apply_default_prompt.py /apply_default_prompt.py
COPY default_system_prompt.md /default_system_prompt.md
RUN chmod a+x /run.sh /healthcheck.py /apply_default_prompt.py

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD ["python3", "/healthcheck.py"]

CMD [ "/run.sh" ]
