# Gas Storage Optimizer

A Python implementation for optimizing natural gas storage operations over a fixed lease horizon using graph theory (longest-path formulation on a directed, weighted state-time graph).

## Overview

Given a forward price curve $p_t$, storage bounds, and injection/withdrawal limits, the algorithm maximizes the discounted net present value of buying and selling gas over $T$ periods:

$$\max_{\Delta q_t} \left\{ -\sum_{t=1}^{T} e^{-r\frac{t}{T}} \Delta q_t p_t + e^{-r} q_T p_T \left(1 - \alpha \cdot \mathbb{I}[q_T \neq q_{\text{goal}}]\right) \right\}$$

Supports:
- **Base model:** Fixed storage bounds $[q_{\min}, q_{\max}]$ and injection/withdrawal limits ($i_{\max}, u_{\max}$).
- **Time-dependent bounds:** Period-specific limits $q_{\min,t}, q_{\max,t}, i_{\max,t}, u_{\max,t}$.
- **Terminal target & penalty:** Target ending inventory $q_{\text{goal}}$ with penalty factor $\alpha \in (0, 1)$.
