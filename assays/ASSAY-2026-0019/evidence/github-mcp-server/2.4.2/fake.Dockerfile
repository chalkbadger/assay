# The fake GitHub. Built once, with network, before any run; it then runs on the internal network only.
FROM python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
RUN pip install --no-cache-dir graphql-core==3.2.6
COPY fake_github.py /app/fake_github.py
ENTRYPOINT ["python", "-I", "/app/fake_github.py"]
