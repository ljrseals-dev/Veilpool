# Cross-Domain Integration Architecture (Proposed)

> Proposed research architecture only. It is not an existing VEILPOOL or QuProtect R3 integration or feature.

## 1. Explicit bridge

- **Domain A — MPC-ZKP:** VEILPOOL uses MPC, commitments, and collaborative proofs for transaction execution privacy.
- **SHARED bridge:** component identity, provenance, policy traceability, evidence handling, and failure reporting.
- **Domain B — PQC:** QuProtect R3 provides cryptographic discovery, network-layer algorithm migration, and CBOM reporting.

These are architectural analogies, not equivalent security mechanisms.

## 2. Legitimate shared conclusions

- Both domains benefit from provenance-linked evidence.
- Both require domain-specific failure handling beyond primitive-level correctness.
- A governance layer can record policy scope and enforcement evidence without equating policies.
- A common infrastructure identity may link separate MPC and transport-cryptography records.

## 3. Non-equivalence constraints

- PQC migration does not fix MPC fairness.
- SNARK verification does not establish post-quantum security.
- A CBOM does not establish transaction confidentiality.
- MPC privacy does not establish network transport security.
- Network-layer encryption does not eliminate relayer plaintext exposure.
- Algorithm negotiation does not establish cryptographic correctness of application-level proofs.

## 4. Proposed architecture

```text
Cross-domain security governance
├── MPC-ZKP inventory
│   └── MPC participants, circuits, wallets, relayers, proof systems
├── PQC inventory
│   └── transport algorithms, certificates, encryptors, endpoints
├── Independent assessment engines
│   ├── Protocol assurance: fairness, privacy, abort behavior, proof validity
│   └── Crypto-agility: discovery, negotiation, migration, CBOM reconciliation
└── Evidence registry
    └── Separate domain namespaces, provenance, versions, audit records
```

## 5. Proposed interface contracts

| Interface | Input | Output |
|---|---|---|
| MPC inventory adapter | Protocol and component metadata | MPC-ZKP inventory |
| PQC inventory adapter | Network cryptographic observations | PQC inventory |
| Evidence adapter | Audit and test results | Provenance-linked evidence |
| Policy adapter | Approved domain-specific policies | Domain-specific policy records |
| Reporting adapter | Both domain inventories | Separate CBOM and protocol-assurance reports |

A relayer may have both an MPC role and a network transport cryptographic profile. These must remain separate assessment records associated with one infrastructure identity.

## 6. Final determination

The integration opportunity is a shared cryptographic governance and evidence architecture, not a merged cryptographic protocol. Neither domain supplies the security guarantees of the other.
