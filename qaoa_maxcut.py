import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

# Define the Problem
# Imagine 4 nodes in a ring : 0-1, 1-2, 2-3, 3-0.
# We want to find the partition that cuts the maximum number of edges.
# For a 4-node ring, the optimal cuts split the graph cleanly (eg: states 0101 or 1010).

def create_qaoa_circuit(gamma, beta):
    qc = QuantumCircuit(4, 4)

    #Step A: Put all qubits in a uniform superposition (+state)
    qc.h(range(4))

    #Step B: Cost unitary (Problem Hamiltonian for a ring graph)
    # Edges: [(0, 1), (1, 2), (2, 3), (3, 0)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for u, v in edges:
        qc.rzz(2 * gamma, u, v)

    #Step C: Mixer unitary (Driver Hamiltonian)
    for qubit in range(4):
        qc.rx(2 * beta, qubit)

    #Step D: Measure all qubits
    qc.measure(range(4), range(4))
    print(qc.draw())
    return qc


#Choose arbitary angle parameters for this quick demo (gamma, beta)
gamma_val = np.pi / 4
beta_val = np.pi / 8
circuit = create_qaoa_circuit(gamma_val, beta_val)

#RUN
ideal_simulator = AerSimulator()
ideal_job = ideal_simulator.run(circuit, shots = 1000)
ideal_counts = ideal_job.result().get_counts()

print("Ideal Counts (No Noise):", ideal_counts)


# Output : Ideal Counts (No Noise): {'0101': 112, '1100': 133, '1001': 127, '1010': 131, '0110': 120, '0011': 129, '1111': 125, '0000': 123}

# Now to use the NISQ - Noise Simulation with Qiskit_Aer's NoiseModel


noise_model = NoiseModel()
error_two_qubit = depolarizing_error(0.05, 2)
noise_model.add_all_qubit_quantum_error(error_two_qubit, ['rzz'])

#Simulator
noisy_simulator = AerSimulator(noise_model=noise_model)
noisy_job = noisy_simulator.run(circuit, shots = 1000)
noisy_count = noisy_job.result().get_counts()

print("Noisy Counts (With hardware noise):", noisy_count)

#Output :
# Ideal Counts (No Noise): {'1111': 124, '0101': 134, '0011': 103, '0110': 120, '0000': 136, '1001': 119, '1100': 134, '1010': 130}
#
# # Visulize
# Because Visulization is the best friend of machine learning, quantum computing, and python

from qiskit.visualization import plot_histogram
fig = plot_histogram([ideal_counts, noisy_count], legend=['Ideal', 'Noisy'], figsize=(12, 6))
plt.title("QAOA Max-cut: Ideal vs. Noisy Probability Distribution")
plt.savefig("qaoa_comparison.png")
print("\nSaved comparison chart to 'qaoa_comparison.png'!")
