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
3. **Zero-Noise Extrapolation (ZNE):** Mathematically reconstructing noiseless probability distributions by intentionally scaling error profiles.

---

## Repository Structure & Documentation

* [`Before.md`](Before.md): Breakdown of the unoptimized QAOA circuit. Analyzes the impact of depolarizing noise, decoherence, and state leakage on uniform quantum superpositions.
* [`After.md`](After.md): Detailed mathematical derivation of the hybrid Scipy-QAOA pipeline, Zero-Noise Extrapolation theory, and analysis of variance amplification in mitigated shot distributions.

---

## How It Works

### 1. Circuit Construction
The Max-Cut problem is mapped onto a 4-qubit parameterized Hamiltonian. The circuit applies alternating cost unitaries $U(C, \gamma) = e^{-i \gamma C}$ and mixer unitaries $U(B, \beta) = e^{-i \beta B}$ across all nodes:

```
     ┌───┐ ┌──────────────┐ ┌─────────────┐ ┌─┐
q_0: ┤ H ├─┤ RZZ(2*gamma) ├─┤ RX(2*beta)  ├─┤M├
     ├───┤ └──────┬───────┘ └─────────────┘ └┬┘
q_1: ┤ H ├────────■──────────────────────────┼─
     └───┘                                   └─
```

### 2. Hybrid Optimization Loop

```
┌────────────────────────┐      Parameters (γ, β)     ┌────────────────────────┐
│   Classical Optimizer  │ ─────────────────────────> │   Quantum Processor    │
│       (COBYLA)         │                            │  (Qiskit Aer Simulator) │
│                        │ <───────────────────────── │                        │
└────────────────────────┘     Expectation Value      └────────────────────────┘
```

The classical optimizer evaluates output measurement counts, calculates the expectation value $\langle H(\gamma, \beta) \rangle$, and iteratively updates the angles $\gamma$ and $\beta$ until the cost function converges.

### 3. Zero-Noise Extrapolation (ZNE)

To remove hardware noise, the optimized circuit is run across three noise scale factors ($\lambda_1 = 1.0$, $\lambda_2 = 1.5$, $\lambda_3 = 2.0$). Linear extrapolation approximates the outcome at the theoretical zero-noise limit:

$$P_{extrapolated} = 3 P(\lambda_1) - 3 P(\lambda_2) + P(\lambda_3)$$

---

## Getting Started

### Prerequisites

* Python 3.10+
* Qiskit 1.0+
* Qiskit Aer
* SciPy
* Matplotlib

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

* **Classical optimization works:** Adding a COBYLA optimization loop shifted output probabilities from a flat, uniform distribution directly to the true optimal Max-Cut states (`0101` and `1010`).
* **Noise causes signal leakage:** Depolarizing noise in two-qubit gates degrades optimal peak counts by approximately 13% on standard noise profiles.
* **Error mitigation trade-offs:** While ZNE successfully recovers global expectation values, applying discrete extrapolation to shot distributions introduces **variance amplification**—a primary challenge in current NISQ systems research.