# The Linux side of the wrapper's 128 tests: ASSAY-2026-0001's own setup, from its evidence/README.md.
ARG BASE
FROM ${BASE}
RUN apt-get update && apt-get install -y --no-install-recommends git procps ca-certificates && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home tester
USER tester
WORKDIR /home/tester
ARG ASSAY_REF
ARG DEADSTOP_REF
RUN git clone --quiet https://github.com/chalkbadger/assay.git && git -C assay checkout --quiet "$ASSAY_REF" \
 && git clone --quiet --no-checkout https://github.com/rahshaun44-byte/deadstop.git \
 && git -C deadstop checkout --quiet --detach "$DEADSTOP_REF" \
 && python3.12 -m venv venv && venv/bin/pip install --quiet -e ./deadstop pytest==9.2.0 \
 && cp assay/assays/ASSAY-2026-0001/evidence/harness/zz_wirth_nonet.py venv/lib/python3.12/site-packages/ \
 && echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
COPY wrap-suites.sh wrap_pins.py compare_wrap.py harness/
