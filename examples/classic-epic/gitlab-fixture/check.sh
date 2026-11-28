#!/bin/sh
set -eu

for task in B C; do
    if test -f "$task.txt"; then
        test "$(cat "$task.txt")" = "Accepted $task"
    fi
done
