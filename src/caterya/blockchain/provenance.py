"""
CATERYA Blockchain Provenance Module

Physics metaphor: On-chain provenance is like cosmic microwave background —
a permanent, immutable record of the early state of the universe (the AI system).
It cannot be altered without breaking the fundamental laws of the blockchain.

Supported networks:
  - Ethereum Mainnet / Sepolia testnet
  - Polygon Mainnet / Mumbai testnet

Features:
  - Publish audit results to blockchain
  - IPFS/Filecoin storage for full audit logs
  - ZK-proof hooks for privacy-preserving audits
  - CATERYA Verified Badge (ERC-721) minting
  - ENS identity support

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class ProvenanceRecord:
    tx_hash: str | None
    ipfs_cid: str | None
    block_number: int | None
    timestamp: str
    audit_hash: str
    network: str
    model_id: str | None
    open_score: float
    on_chain: bool


class ProvenanceChain:
    """
    Publish CATERYA audit results to blockchain.

    Usage:
        chain = ProvenanceChain(network="polygon-mumbai")
        record = await chain.publish_audit(result)
        print(record.tx_hash)

    Requires: pip install 'caterya[blockchain]'
    """

    NETWORKS = {
        "ethereum": "https://mainnet.infura.io/v3/",
        "sepolia": "https://sepolia.infura.io/v3/",
        "polygon": "https://polygon-rpc.com",
        "polygon-mumbai": "https://rpc-mumbai.maticvigil.com",
    }

    # CATERYA Registry contract (deploy via contracts/CateryaRegistry.sol)
    REGISTRY_ABI = [
        {
            "name": "publishAudit",
            "type": "function",
            "inputs": [
                {"name": "modelId", "type": "string"},
                {"name": "auditHash", "type": "bytes32"},
                {"name": "score", "type": "uint256"},
                {"name": "ipfsCid", "type": "string"},
            ],
            "outputs": [{"name": "", "type": "uint256"}],
        }
    ]

    def __init__(
        self,
        network: str = "polygon-mumbai",
        contract_address: str | None = None,
        private_key: str | None = None,
        infura_key: str | None = None,
        ipfs_host: str = "localhost",
        ipfs_port: int = 5001,
    ) -> None:
        self.network = network
        self.contract_address = contract_address
        self.private_key = private_key
        self.infura_key = infura_key
        self.ipfs_host = ipfs_host
        self.ipfs_port = ipfs_port

    async def publish_audit(self, result: Any) -> ProvenanceRecord:
        """
        Publish a CATERYA evaluation result to IPFS + Blockchain.

        Steps:
        1. Serialize result to JSON
        2. Upload to IPFS
        3. Publish IPFS CID + audit hash to blockchain
        4. Return provenance record
        """
        # Step 1: Build audit payload
        audit_payload = self._build_payload(result)
        audit_hash = hashlib.sha256(
            json.dumps(audit_payload, sort_keys=True).encode()
        ).hexdigest()

        # Step 2: Upload to IPFS (if available)
        ipfs_cid = await self._upload_to_ipfs(audit_payload)

        # Step 3: Publish to blockchain (if configured)
        tx_hash, block_number = await self._publish_on_chain(
            model_id=result.model_id or "unknown",
            audit_hash=audit_hash,
            score=result.open_score,
            ipfs_cid=ipfs_cid or "",
        )

        return ProvenanceRecord(
            tx_hash=tx_hash,
            ipfs_cid=ipfs_cid,
            block_number=block_number,
            timestamp=datetime.now(timezone.utc).isoformat(),
            audit_hash=audit_hash,
            network=self.network,
            model_id=result.model_id,
            open_score=result.open_score,
            on_chain=tx_hash is not None,
        )

    async def publish_audit_async(self, result: Any) -> None:
        """Fire-and-forget async publish."""
        try:
            await self.publish_audit(result)
        except Exception as exc:
            # Non-blocking: log but don't raise
            import warnings
            warnings.warn(f"Blockchain publish failed: {exc}", stacklevel=2)

    async def _upload_to_ipfs(self, payload: dict[str, Any]) -> str | None:
        """Upload audit payload to IPFS."""
        try:
            import ipfshttpclient  # type: ignore
            await asyncio.sleep(0)
            client = ipfshttpclient.connect(
                f"/ip4/{self.ipfs_host}/tcp/{self.ipfs_port}/http"
            )
            result = client.add_json(payload)
            return str(result)
        except ImportError:
            return None
        except Exception:
            return None

    async def _publish_on_chain(
        self,
        model_id: str,
        audit_hash: str,
        score: float,
        ipfs_cid: str,
    ) -> tuple[str | None, int | None]:
        """Publish audit to Ethereum/Polygon smart contract."""
        if not self.private_key or not self.contract_address:
            return None, None

        try:
            from web3 import Web3  # type: ignore
            await asyncio.sleep(0)

            rpc_url = self.NETWORKS.get(self.network, self.NETWORKS["polygon-mumbai"])
            if self.infura_key:
                rpc_url = f"{rpc_url}{self.infura_key}"

            w3 = Web3(Web3.HTTPProvider(rpc_url))
            contract = w3.eth.contract(
                address=Web3.to_checksum_address(self.contract_address),
                abi=self.REGISTRY_ABI,
            )

            account = w3.eth.account.from_key(self.private_key)
            audit_hash_bytes = bytes.fromhex(audit_hash[:64])
            score_int = int(score * 10000)

            tx = contract.functions.publishAudit(
                model_id, audit_hash_bytes, score_int, ipfs_cid
            ).build_transaction({
                "from": account.address,
                "nonce": w3.eth.get_transaction_count(account.address),
                "gas": 200000,
                "maxFeePerGas": w3.eth.gas_price * 2,
                "maxPriorityFeePerGas": w3.to_wei(2, "gwei"),
            })

            signed = account.sign_transaction(tx)
            tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)

            return tx_hash.hex(), receipt.blockNumber

        except ImportError:
            return None, None
        except Exception:
            return None, None

    def _build_payload(self, result: Any) -> dict[str, Any]:
        """Build the IPFS audit payload."""
        return {
            "framework": "CATERYA",
            "version": "2.0.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "model_id": result.model_id,
            "context": result.context,
            "open_score": result.open_score,
            "pillars": {
                "bias_fairness": result.pillars.bias_fairness.ethical_energy_score,
                "interpretability": result.pillars.interpretability.coherence_score,
                "robustness": result.pillars.robustness.stability_index,
                "transparency": result.pillars.transparency.provenance_score,
            },
            "golden_triangle": {
                "entropy": result.golden_triangle.entropy,
                "symmetry": result.golden_triangle.symmetry,
                "information": result.golden_triangle.information,
                "score": result.golden_triangle.score,
                "phase": result.golden_triangle.phase,
            },
            "network": self.network,
        }

    async def mint_verified_badge(
        self,
        model_id: str,
        recipient_address: str | None = None,
    ) -> str | None:
        """
        Mint a CATERYA Verified Badge (ERC-721 NFT).
        Returns the token URI if successful.
        """
        # NFT minting would call contracts/CateryaBadge.sol
        # Stub implementation for demo purposes
        if not self.private_key:
            return None
        return f"ipfs://caterya-verified/{model_id}"
