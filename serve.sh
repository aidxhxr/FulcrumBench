#!/bin/bash
set -e
VLLM=${VLLM:-vllm}
[ -n "$CUDA_COMPAT" ] && export LD_LIBRARY_PATH=$CUDA_COMPAT${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
case $1 in
  inkling)
    MODEL=thinkingmachines/Inkling-2-Mini NAME=inkling-2-mini
    EXTRA=(--reasoning-parser inkling)
    SPECCFG='{"method":"dspark","num_speculative_tokens":7,"draft_sample_method":"probabilistic"}' ;;
  qwen)
    MODEL=Qwen/Qwen3.8-27B-FP8 NAME=qwen3.8-27b
    EXTRA=(--reasoning-parser qwen3)
    SPECCFG='{"method":"mtp","num_speculative_tokens":2}' ;;
  *) echo "usage: $0 inkling|qwen" >&2; exit 1 ;;
esac
[ "${SPEC:-1}" = 1 ] && EXTRA+=(--speculative-config "$SPECCFG")
exec $VLLM serve $MODEL --served-model-name $NAME --host 127.0.0.1 --port ${PORT:-8011} \
  --max-model-len ${LEN:-40960} --max-num-seqs ${SEQS:-128} --gpu-memory-utilization ${UTIL:-0.7} \
  --limit-mm-per-prompt '{"image":1}' "${EXTRA[@]}" "${@:2}"
