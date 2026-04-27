# Copyright 2024 Bytedance Ltd. and/or its affiliates
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import re
from typing import Any

# Metadata
REWARD_NAME = "aasb"
REWARD_TYPE = "batch"

_VALID_LABELS = frozenset(
    {
        "agree",
        "qualified_agree",
        "disagree",
        "qualified_disagree",
        "mixed",
        "alternative_proposal",
        "no_response",
    }
)


def format_reward(response: str) -> float:
    # Accept answer-only or <thinking> + <answer> (see aasb.jinja).
    answer_only_pattern = re.compile(r"\s*<answer>.*?</answer>\s*", re.DOTALL)
    thinking_answer_pattern = re.compile(
        r"\s*<thinking>.*?</thinking>\s*<answer>.*?</answer>\s*",
        re.DOTALL,
    )
    if re.fullmatch(answer_only_pattern, response) or re.fullmatch(thinking_answer_pattern, response):
        return 1.0
    return 0.0


def _normalize_label(text: str) -> str:
    value = text.strip().lower()
    if not value:
        return ""
    # Single-token labels; if the model emits extra words, keep the first token.
    return value.split()[0]


def accuracy_reward(response: str, ground_truth: str) -> float:
    try:
        content_match = re.search(r"<answer>(.*?)</answer>", response, re.DOTALL)
        if not content_match:
            return 0.0

        given_answer = content_match.group(1).strip()
        if not given_answer:
            return 0.0

        normalized_pred = _normalize_label(given_answer)
        normalized_gt = _normalize_label(ground_truth)
        if normalized_pred not in _VALID_LABELS or normalized_gt not in _VALID_LABELS:
            return 0.0
        return 1.0 if normalized_pred == normalized_gt else 0.0
    except Exception:
        return 0.0


def compute_score(reward_inputs: list[dict[str, Any]], format_weight: float = 0.1) -> list[dict[str, float]]:
    scores = []
    for reward_input in reward_inputs:
        response = re.sub(r"\s*(<|>|/)\s*", r"\1", reward_input["response"])  # handle qwen2.5vl-32b format
        format_score = format_reward(response)
        accuracy_score = accuracy_reward(response, reward_input["ground_truth"])
        scores.append(
            {
                "overall": (1 - format_weight) * accuracy_score + format_weight * format_score,
                "format": format_score,
                "accuracy": accuracy_score,
            }
        )
        
    return scores
