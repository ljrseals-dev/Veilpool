# Domain-Separated Threat Models — VEILPOOL × QuProtect R3

> These models are orthogonal and must not be merged, averaged, or cross-attributed. Cross-domain conclusions belong only in `integration-architecture.md`.

## 1. VEILPOOL — MPC-ZKP

### Security objectives
- Keep order details private and preserve wallet-state confidentiality.
- Validate matching correctness and inconsistent inputs.
- Limit discovery-layer leakage and selective-abort exploitation.
- Assess relayer concentration, compromise, and wallet liveness.

### Threat inventory

| Threat | Attack surface | Potential consequence |
|---|---|---|
| Discovery leakage | Order discovery | Trading-intent exposure |
| Selective abort | MPC execution | Counterparty profiling |
| Invalid commitments | Input validation | Wallet griefing |
| Relayer concentration | Infrastructure | Censorship and availability risk |
| Plaintext wallet visibility | Relayer operations | Confidentiality exposure |
| Circuit constraints | SNARK implementation | Insufficient proof guarantees |
| PRNG backward-security gap | Randomness generation | Historical-state protection concern |
| Fiat-Shamir VKey omission | Transcript construction | Challenge-binding concern |

### Correctness versus fairness

MPC-with-abort may provide correctness without fairness. A malicious participant may still abort strategically. Therefore, correctness does not imply fairness, and private commitments do not imply complete execution privacy.

### Proposed controls (not existing functionality)

| Priority | Control | Acceptance evidence |
|---|---|---|
| Critical | Input-consistency validation | Invalid commitments rejected before state transitions |
| Critical | Selective-abort analysis | Adversarial abort tests and leakage measurements |
| Critical | Relayer confidentiality assessment | Documented plaintext access boundaries |
| High | Discovery privacy review | Quantified intent leakage |
| High | Relayer topology assessment | Traffic distribution and independent-node measurements |
| High | Circuit remediation review | Independent circuit review and regression tests |
| High | Fiat-Shamir transcript review | Complete challenge-binding specification |
| High | PRNG review | Documented forward/backward security properties |
| Medium | Wallet recovery and liveness tests | Recovery under malicious participant behavior |

A security assessment must not pass solely because proof verification succeeds.

## 2. QuProtect R3 — PQC

### Security objectives
- Discover cryptographic assets and dependencies.
- Rank exposure and support policy-driven algorithm transitions.
- Preserve traffic continuity during supported negotiation.
- Record cryptographic posture in a CBOM.
- Support staged migration and subsequent crypto-agility.

### Architecture

```text
Security administrator -> policy definition
QuProtect Orchestrator -> policy distribution to scoped encryptors
Encryptors             -> algorithm renegotiation
Reporting              -> CBOM and migration evidence
```

### Three pillars

| Pillar | Function | Expected evidence |
|---|---|---|
| Recon | Cryptographic discovery and exposure ranking | Inventory and exposure report |
| Resilience | Policy-driven remediation | Negotiation and migration logs |
| Reporting | CycloneDX CBOM | Machine-readable cryptographic inventory |

### Threat inventory

| Threat | Risk | Required validation |
|---|---|---|
| Cryptographic blind spots | Unknown legacy algorithms | Discovery coverage testing |
| Incorrect migration policy | Weak or incompatible algorithms | Policy validation |
| Negotiation downgrade | Reversion to weaker algorithms | Downgrade-resistance testing |
| Partial rollout | Inconsistent posture | Scope reconciliation |
| Orchestrator compromise | Unauthorized policy changes | Administrative authorization and integrity |
| Unsupported peer | Negotiation failure | Compatibility testing |
| CBOM drift | Incorrect inventory | Reconciliation against observed connections |
| False compliance assumptions | Misrepresented posture | Independent validation |

### Standards references

NIST FIPS 203 (ML-KEM), NIST FIPS 204 (ML-DSA), SLH-DSA, CycloneDX, CNSA 2.0, FIPS 140-3, FedRAMP, IL6, mTLS, and NIST CSWP 39-upd1 are references supplied in Source B. Their mention does not establish deployment certification, compliance, or validation.

### Mandatory product boundary

> IS NOT: QKD; discovery point tool; application rewrite; data-at-rest encryption; new hardware.

QuProtect R3 is described as software-only network-layer cryptographic agility. Do not infer endpoint detection, storage encryption, quantum key distribution, or application-level cryptographic migration.

### Proposed controls

- Authenticate and authorize policy changes.
- Test algorithm downgrade resistance and peer compatibility.
- Test rollback and failed-negotiation handling.
- Reconcile CBOM entries against observed traffic.
- Preserve migration audit trails.
- Validate algorithm implementations and cryptographic module boundaries.
- Distinguish successful negotiation from demonstrated compliance.
