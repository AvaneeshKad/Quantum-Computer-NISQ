# Before Optimization and Error Mitigation

![QAOA Comparison](qaoa_comparison.png)

## Overview of the Initial State
The visualization above illustrates the probability distribution of a four node Max-Cut problem evaluated using the Quantum Approximate Optimization Algorithm on both an ideal noiseless simulator and a simulated noisy hardware backend. 

## Why the Ideal Distribution is Flat
The blue bars representing the ideal execution show a uniform and widely distributed set of outcomes across various bitstrings. This occurs because the circuit parameters gamma and beta were set to arbitrary static values rather than being optimized. Without a classical optimization loop to tune these rotation angles, the quantum state does not constructively interfere at the true optimal solutions. Instead, probability mass remains scattered across multiple valid and invalid partitions.

## The Impact of Hardware Noise
The orange bars representing the noisy simulation introduce a critical phenomenon unique to Noisy Intermediate Scale Quantum devices. Notice the appearance of small count values between five and fourteen in states like zero zero zero one or zero zero one zero. Mathematically, these states should have a zero probability of occurrence under this specific circuit construction. 

## Why Noise is Fundamentally Destructive
Hardware noise acts as an uncontrolled stochastic process that degrades quantum information through several mechanisms:
* **Depolarizing Errors:** Random Pauli operations corrupt qubit states mid circuit transforming pure states into mixed states.
* **Decoherence and Relaxation:** Interaction with the external environment causes qubits to lose their phase coherence and decay to the ground state before measurement occurs.
* **State Leakage:** Probability amplitude leaks out of the computational subspace into orthogonal errors that manifest as unexpected bitstrings upon measurement.

Ultimately, noise destroys the quantum signal. As circuit depth increases, the probability of encountering a fault grows exponentially, causing the output distribution to collapse into a completely random uniform mixture where useful computational information is entirely lost.
