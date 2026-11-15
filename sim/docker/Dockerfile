# Môi trường mô phỏng Tor cho đồ án NT140 – Nhóm 6
# Gồm: Shadow, tor, tgen (+tgentools), oniontrace (+oniontracetools), tornettools
#
# Hai cấu hình (chọn bằng --build-arg):
#   MẶC ĐỊNH ("latest")  : Ubuntu 24.04 + Shadow v3.3.0 + tor mới nhất + tgen/oniontrace/tornettools nhánh main
#   DỰ PHÒNG ("ci-pinned"): đúng bộ phiên bản mà CI của tornettools đã chạy thành công
#       --build-arg BASE=ubuntu:22.04 \
#       --build-arg SHADOW_REF=7ba17fb598d930c1368a6af08bb701ac7d16051d \
#       --build-arg TOR_REF=tor-0.4.7.13 \
#       --build-arg TGEN_REF=3d7788bad362b4487d1145da93ab2fdb73c9b639 \
#       --build-arg ONIONTRACE_REF=9e0e83ceb0765bc915a2888bcc02e68a5a9b848f
#   (nguồn: https://github.com/shadow/tornettools/blob/main/.github/workflows/run_all_steps.yml)
#
# Mọi chương trình được cài vào /root/.local vì tornettools sinh cấu hình
# trỏ tới ~/.local/bin/{tor,tgen,oniontrace} (SHADOW_INSTALL_PREFIX = "~/.local").

ARG BASE=ubuntu:24.04
FROM ${BASE}

ARG BASE=ubuntu:24.04
ARG SHADOW_REF=v3.3.0
ARG TOR_REF=tor-0.4.9.17
ARG TGEN_REF=main
ARG ONIONTRACE_REF=main
ARG TORNETTOOLS_REF=main

ENV DEBIAN_FRONTEND=noninteractive \
    HOME=/root \
    PATH=/root/.local/bin:/root/.cargo/bin:/opt/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    CONTAINER=${BASE} \
    CC=gcc \
    CXX=g++

# ---- gói hệ thống chung -------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl wget git xz-utils sudo stow procps util-linux findutils \
        build-essential gcc g++ make cmake pkg-config autoconf automake \
        python3 python3-dev python3-pip python3-venv \
        libglib2.0-0 libglib2.0-dev libigraph-dev libclang-dev libc-dbg netbase \
        libevent-dev libssl-dev zlib1g zlib1g-dev \
        libxml2 libxml2-dev libxslt1.1 libxslt1-dev libpng-dev libfreetype6 libfreetype6-dev \
        libblas-dev liblapack-dev \
        faketime dstat \
    && rm -rf /var/lib/apt/lists/*

# Python dùng chung trong venv (Ubuntu 24.04 chặn pip cài vào hệ thống)
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir --upgrade pip wheel

# ---- Rust (Shadow viết bằng Rust + C) -----------------------------------------
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --no-modify-path --profile minimal

WORKDIR /opt/src

# ---- Shadow -------------------------------------------------------------------
RUN git clone https://github.com/shadow/shadow.git && cd shadow && git checkout ${SHADOW_REF} \
    && /opt/venv/bin/pip install --no-cache-dir PyYaml "networkx>=2.5" \
    && ./setup build --clean -j"$(nproc)" --prefix /root/.local \
    && ./setup install

# ---- tor ----------------------------------------------------------------------
RUN git clone --depth 1 --branch ${TOR_REF} https://gitlab.torproject.org/tpo/core/tor.git \
    && cd tor && ./autogen.sh \
    && ./configure --disable-asciidoc --disable-unittests --disable-manpage --disable-html-manual \
                   --disable-lzma --disable-zstd --prefix=/root/.local \
    && make -j"$(nproc)" && make install

# ---- tgen + tgentools ---------------------------------------------------------
RUN git clone https://github.com/shadow/tgen.git && cd tgen && git checkout ${TGEN_REF} \
    && mkdir build && cd build && cmake .. -DCMAKE_INSTALL_PREFIX=/root/.local \
    && make -j"$(nproc)" && make install \
    && /opt/venv/bin/pip install --no-cache-dir -r ../tools/requirements.txt \
    && /opt/venv/bin/pip install --no-cache-dir -I ../tools

# ---- oniontrace + oniontracetools ---------------------------------------------
RUN git clone https://github.com/shadow/oniontrace.git && cd oniontrace && git checkout ${ONIONTRACE_REF} \
    && mkdir build && cd build && cmake .. -DCMAKE_INSTALL_PREFIX=/root/.local \
    && make -j"$(nproc)" && make install \
    && /opt/venv/bin/pip install --no-cache-dir -r ../tools/requirements.txt \
    && /opt/venv/bin/pip install --no-cache-dir -I ../tools

# ---- tornettools --------------------------------------------------------------
RUN git clone https://github.com/shadow/tornettools.git && cd tornettools && git checkout ${TORNETTOOLS_REF} \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt \
    && /opt/venv/bin/pip install --no-cache-dir -I .

# tmodel (mô hình lưu lượng PrivCount) dùng cho stage/generate
RUN git clone --depth 1 https://github.com/tmodel-ccs2018/tmodel-ccs2018.github.io.git /opt/tmodel-ccs2018.github.io

# tornettools generate cần tor-gencert trong PATH (đã nằm trong /root/.local/bin sau make install)
RUN which shadow tor tgen oniontrace tor-gencert tornettools && tor --version && (shadow --version || true)

WORKDIR /work
CMD ["/bin/bash"]
