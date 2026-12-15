#!/bin/bash
# 2026-12-10: run ~/evals full suite on forum-fast, then leave forum-fast serving and restart the proxy.
cd ~/evals
timeout 43200 ./bench/run /home/ryanb/recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml
echo "bench exit $?"
~/.local/bin/sparkrun stop /home/ryanb/recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml
sudo -n systemctl stop sparkrun-proxy.service
timeout 1800 ~/.local/bin/sparkrun run --trust --no-follow /home/ryanb/recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml
sudo -n systemctl start sparkrun-proxy.service
echo "done $(date -u)"
