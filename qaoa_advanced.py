import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit.visualization import plot_histogram

def get_maxcut_cost(bitstring):
    cut = 0
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for u, v in edges:
        if bitstring[u] != bitstring[v]:
            cut += 1
    return cut

def create_qaoa_circuit(gamma, beta):
    qc = QuantumCircuit(4, 4)
    qc.h(range(4))
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for u, v in edges:
        qc.rzz(2 * gamma, u, v)
    for qubit in range(4):
        qc.rx(2 * beta, qubit)
    qc.measure(range(4), range(4))
    return qc

def compute_expectation(counts):
    total_shots = sum(counts.values())
    avg_cost = 0
    for bitstring, count in counts.items():
        rev_bitstring = bitstring[::-1]
        cost = get_maxcut_cost(rev_bitstring)
        avg_cost += cost * (count / total_shots)
    return avg_cost

def objective_function(params):
    gamma, beta = params
    qc = create_qaoa_circuit(gamma, beta)
    sim = AerSimulator()
    t_qc = transpile(qc, sim)
    job = sim.run(t_qc, shots=1000)
    result = job.result()  # FIXED: get Result from AerJob first
    counts = result.get_counts()
    return -compute_expectation(counts)

print("Running classical optimization (COBYLA)...")
initial_params = [0.5, 0.5]
result = minimize(objective_function, initial_params, method='COBYLA', options={'maxiter': 40})
opt_gamma, opt_beta = result.x
print(f"Optimal angles found -> gamma: {opt_gamma:.4f}, beta: {opt_beta:.4f}")

# Ideal simulation with optimized parameters
ideal_sim = AerSimulator()
ideal_qc = create_qaoa_circuit(opt_gamma, opt_beta)
ideal_tqc = transpile(ideal_qc, ideal_sim)
ideal_counts = ideal_sim.run(ideal_tqc, shots=1000).result().get_counts()

# Noisy simulation level 1 (Base noise)
noise_model_base = NoiseModel()
error_base = depolarizing_error(0.04, 2)
noise_model_base.add_all_qubit_quantum_error(error_base, ['rzz'])
noisy_sim_base = AerSimulator(noise_model=noise_model_base)
counts_scale_1 = noisy_sim_base.run(transpile(ideal_qc, noisy_sim_base), shots=1000).result().get_counts()

# Noisy simulation level 1.5 (Mid noise)
noise_model_mid = NoiseModel()
error_mid = depolarizing_error(0.08, 2)
noise_model_mid.add_all_qubit_quantum_error(error_mid, ['rzz'])
noisy_sim_mid = AerSimulator(noise_model=noise_model_mid)
counts_scale_1_5 = noisy_sim_mid.run(transpile(ideal_qc, noisy_sim_mid), shots=1000).result().get_counts()

# Noisy simulation level 2 (High noise)
noise_model_high = NoiseModel()
error_high = depolarizing_error(0.12, 2)
noise_model_high.add_all_qubit_quantum_error(error_high, ['rzz'])
noisy_sim_high = AerSimulator(noise_model=noise_model_high)
counts_scale_2 = noisy_sim_high.run(transpile(ideal_qc, noisy_sim_high), shots=1000).result().get_counts()

# Zero-Noise Extrapolation (ZNE) post-processing
mitigated_counts = {}
all_states = set(list(counts_scale_1.keys()) + list(counts_scale_1_5.keys()) + list(counts_scale_2.keys()))
for state in all_states:
    c1 = counts_scale_1.get(state, 0)
    c1_5 = counts_scale_1_5.get(state, 0)
    c2 = counts_scale_2.get(state, 0)
    extrapolated = 3 * c1 - 3 * c1_5 + c2
    mitigated_counts[state] = max(0, int(extrapolated))

fig = plot_histogram(
    [ideal_counts, counts_scale_1, mitigated_counts],
    legend=['Ideal (Noiseless)', 'Noisy Hardware', 'Error-Mitigated (ZNE)'],
    figsize=(14, 6)
)
plt.title("Optimized QAOA Max-Cut: Ideal vs Noisy vs Error-Mitigated")
plt.savefig("qaoa_advanced_comparison.png", dpi=300, bbox_inches="tight")
print("Advanced execution complete! Results saved to qaoa_advanced_comparison.png")
