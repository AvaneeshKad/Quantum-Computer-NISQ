# Quantum-Computer-NISQ

![Qiskit](https://img.shields.io/badge/Qiskit-1.0+-6929C4?style=for-the-badge&logo=qiskit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-COBYLA-8CA1AF?style=for-the-badge&logo=scipy&logoColor=white)
![Quantum Era](https://img.shields.io/badge/Era-NISQ-FF6F00?style=for-the-badge)

A hands-on empirical study on the limits and capabilities of **Noisy Intermediate-Scale Quantum (NISQ)** hardware. This project demonstrates how classical optimization (COBYLA) and algorithmic error mitigation (Zero-Noise Extrapolation) can solve combinatorial problems like **Max-Cut** on noisy quantum devices.

---

## Executive Summary

Current quantum processors operate without full fault-tolerant quantum error correction (QEC). Every quantum operation introduces environmental decoherence and gate errors. This repository tracks the systematic progression of solving a 4-node ring graph Max-Cut problem using the **Quantum Approximate Optimization Algorithm (QAOA)**:

1. **Unoptimized & Noisy Baseline:** Demonstrating signal degradation and parameter randomness on unmitigated hardware simulations.
2. **Hybrid Classical-Quantum Optimization:** Using classical iterative solvers to tune circuit parameters ($\gamma, \beta$) and force state convergence on optimal solutions.
3. **Zero-Noise Extrapolation (ZNE):** Mathematically reconstructing noiseless probability distributions by intentionally scaling error profiles and extrapolating back to the theoretical zero-noise limit.

---

## Repository Structure & Documentation

- [`Before.md`](Before.md): Breakdown of the unoptimized QAOA circuit. Analyzes the impact of depolarizing noise, decoherence, and state leakage on uniform quantum superpositions.
- [`After.md`](After.md): Detailed mathematical derivation of the hybrid SciPy-QAOA pipeline, Zero-Noise Extrapolation theory, and analysis of variance amplification in mitigated shot distributions.

---

## The Max-Cut Problem & Real-World Applications

### Problem Statement

The **Max-Cut problem** is a fundamental graph optimization challenge. Given an undirected, unweighted graph $G = (V, E)$ consisting of vertices ($V$, representing nodes/cities) and edges ($E$, representing connections), the objective is to partition the vertices into two opposing sets (Group $0$ and Group $1$) such that the number of edges crossing between the two distinct groups is **maximized**.

Mathematically, given binary variables $z_i \in \{0, 1\}$ for each node $i$, we maximize the cost function $C(z)$:

$$C(z) = \sum_{(u,v) \in E} \frac{1 - (-1)^{z_u - z_v}}{2}$$

### Real-World Applications

While tested here on a small 4-node ring graph, Max-Cut directly models complex resource-allocation and partitioning challenges across major industries:

1. **Physics & Materials Science (Spin Glasses):** Modeling anti-ferromagnetic materials where adjacent atomic spins naturally want to point in opposite directions to minimize local magnetic energy states.
2. **Financial Portfolio Optimization:** Grouping competing or correlated financial assets into opposing buckets to maximize market diversification and hedge overall portfolio risk.
3. **Wireless Communications (Frequency Assignment):** Assigning frequency channels to adjacent cell towers or Wi-Fi routers to ensure neighboring transmitters operate on different channels, minimizing signal interference and maximizing throughput.
4. **VLSI Microchip Circuit Design:** Partitioning millions of microscopic logic gates onto silicon layout regions to minimize physical wire crossings, electrical resistance, and thermal/timing delays.

---

## What is QAOA & How We Used It

### What is QAOA?

The **Quantum Approximate Optimization Algorithm (QAOA)** is a hybrid quantum-classical algorithm designed specifically for NISQ hardware. It uses parameterized quantum circuits to explore combinatorial solution spaces, guided by a classical optimizer.

### Why an Unoptimized Circuit Fails

In our initial baseline execution (`Before.md`), even an ideal (noiseless) simulator produced a **flat, uniform probability distribution** across all 16 possible bitstrings. Because the circuit rotation angles ($\gamma$ and $\beta$) were set to arbitrary static values, the quantum state failed to experience constructive interference at the optimal answers. Probability mass remained scattered equally across valid and invalid partitions.

### How the QAOA Optimizer Solved It

We integrated a classical optimization loop using the **COBYLA** (Constrained Optimization By Linear Approximation) method via SciPy:

1. The quantum circuit prepares an initial uniform superposition state $\ket{++...}$ and applies parameterized cost unitaries $U_C(\gamma) = e^{-i \gamma H_C}$ and mixer unitaries $U_B(\beta) = e^{-i \beta H_B}$.
2. The quantum processor measures the output bitstrings, and the classical optimizer calculates the expectation value $\langle H(\gamma, \beta) \rangle$.
3. COBYLA iteratively updates the angles $\gamma$ and $\beta$, steering the quantum state through Hilbert space until constructive interference concentrates probability peaks directly onto the optimal solutions.

---

## Interpreting the Results: What Do `0101` and `1010` Mean?

When the QAOA pipeline successfully optimizes the circuit, the output probability distribution spikes sharply at the bitstrings **`0101`** and **`1010`**. Here is what these binary strings translate to physically in our 4-node ring graph ($q_0, q_1, q_2, q_3$):

* **Mapping Binary to Groups:**
  * `0` = Assigned to Group A
  * `1` = Assigned to Group B

* **Decoding `0101`:**
  * Node $q_0$ = `0` (Group A)
  * Node $q_1$ = `1` (Group B)
  * Node $q_2$ = `0` (Group A)
  * Node $q_3$ = `1` (Group B)

* **Edge Cuts in the Ring:**
  Because our 4 nodes are connected in a ring ($q_0-q_1$, $q_1-q_2$, $q_2-q_3$, $q_3-q_0$), every adjacent pair connects a `0` to a `1`:
  * Edge 1 ($q_0-q_1$): Group A to Group B (**Cut!**)
  * Edge 2 ($q_1-q_2$): Group B to Group A (**Cut!**)
  * Edge 3 ($q_2-q_3$): Group A to Group B (**Cut!**)
  * Edge 4 ($q_3-q_0$): Group B to Group A (**Cut!**)

This results in a **maximum cut value of 4** (all edges cut), perfectly solving the combinatorial objective.

---

## Why is Extrapolation (ZNE) Necessary?

In the **NISQ era**, real quantum hardware is subject to environmental noise—such as qubit relaxation ($T_1$), phase decoherence ($T_2$), control pulse miscalibrations, and two-qubit gate errors ($R_{ZZ}$). This noise degrades state fidelity, causing probability mass to leak away from the true optimal states (`0101` and `1010`) into non-optimal background states.

Because physical noise cannot be eliminated at the hardware level without fault-tolerant quantum error correction, we use **Zero-Noise Extrapolation (ZNE)**:
1. **Noise Scaling:** We artificially scale the physical noise level $\lambda$ (e.g., $\lambda_1 = 1.0$, $\lambda_2 = 1.5$, $\lambda_3 = 2.0$) by stretching gate duration or inserting identity gate pairs ($U U^\dagger$).
2. **Mathematical Extrapolation:** By sampling the quantum state across these distinct noise levels, we fit a linear/polynomial curve to the measurement data and extrapolate backward to estimate the counts at the theoretical **zero-noise limit ($\lambda = 0$)**.

### Mitigation Code Breakdown

```python
mitigated_counts = {}
all_states = set(list(counts_scale_1.keys()) + list(counts_scale_1_5.keys()) + list(counts_scale_2.keys()))
for state in all_states:
    c1 = counts_scale_1.get(state, 0)
    c1_5 = counts_scale_1_5.get(state, 0)
    c2 = counts_scale_2.get(state, 0)
    extrapolated = 3 * c1 - 3 * c1_5 + c2
    mitigated_counts[state] = max(0, int(extrapolated))
```

* **`all_states` Aggregation:** Creates a master set of all bitstrings measured across all three noise runs to prevent key lookup errors.
* **Extrapolation Formula (`3*c1 - 3*c1_5 + c2`):** Applies the specific numerical weights derived from Richardson/polynomial extrapolation to reconstruct the noiseless state probability.
* **Physical Bounding (`max(0, int(...))`):** Ensures that the resulting extrapolated values remain valid discrete non-negative integer shot counts, preventing unphysical negative counts caused by noise fluctuations.

---

## Technical Overview & Architecture

### 1. Circuit Construction

The Max-Cut problem is mapped onto a 4-qubit parameterized Hamiltonian. The circuit applies alternating cost unitaries $U(C, \gamma) = e^{-i \gamma C}$ and mixer unitaries $U(B, \beta) = e^{-i \beta B}$ across all nodes:

```
    ┌───┐ ┌──────────────┐ ┌─────────────┐ ┌─┐
q_0: ┤ H ├─┤ RZZ(2*gamma) ├─┤ RX(2*beta)  ├─┤M├
    ├───┤ └──────┬───────┘ └─────────────┘ └┬┘
q_1: ┤ H ├────────■──────────────────────────┼─
    └───┘                                    └─
```

### 2. Hybrid Optimization Loop

```
┌────────────────────────┐       Parameters (γ, β)       ┌────────────────────────┐
│   Classical Optimizer  │ ─────────────────────────> │   Quantum Processor    │
│        (COBYLA)        │                            │ (Qiskit Aer Simulator) │
│                        │ <───────────────────────── │                        │
└────────────────────────┘      Expectation Value     └────────────────────────┘
```

### 3. Zero-Noise Extrapolation (ZNE)

Linear extrapolation approximates the outcome at the theoretical zero-noise limit across noise scales $\lambda_1 = 1.0$, $\lambda_2 = 1.5$, $\lambda_3 = 2.0$:

$$P_{\text{extrapolated}} = 3 P(\lambda_1) - 3 P(\lambda_{1.5}) + P(\lambda_2)$$

---

## Getting Started

### Prerequisites

- Python 3.10+
- Qiskit 1.0+
- Qiskit Aer
- SciPy
- Matplotlib

### Installation & Execution

```bash
# Clone repository
git clone https://github.com/your-username/Quantum-Computer-NISQ.git
cd Quantum-Computer-NISQ

# Install dependencies
pip install qiskit qiskit-aer scipy matplotlib

# Run baseline unoptimized execution
python3 qaoa_maxcut.py

# Run classical optimization and ZNE mitigation pipeline
python3 qaoa_advanced.py
```

---

## Key Findings

- **Classical optimization works:** Adding a COBYLA optimization loop shifted output probabilities from a flat, uniform distribution directly to the true optimal Max-Cut states (`0101` and `1010`).
- **Noise causes signal leakage:** Depolarizing noise in two-qubit gates degrades optimal peak counts by approximately 13% on standard noise profiles.
- **Error mitigation trade-offs:** While ZNE successfully recovers global expectation values, applying discrete extrapolation to shot distributions introduces **variance amplification**—a primary challenge in current NISQ systems research.