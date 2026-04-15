// SPDX-License-Identifier: Apache-2.0
// CATERYA Registry Smart Contract v2.0
// Author: Ary HH (Caterya Technology)
// Deploy on: Polygon Mumbai / Ethereum Sepolia

pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/utils/Counters.sol";

/**
 * @title CateryaRegistry
 * @notice On-chain registry for CATERYA ethical AI audit results.
 * 
 * Physics metaphor: The blockchain is the cosmic ledger — immutable records
 * of every AI system's ethical state, verifiable by anyone in the universe.
 */
contract CateryaRegistry is Ownable {
    using Counters for Counters.Counter;

    Counters.Counter private _auditIds;

    struct AuditRecord {
        string modelId;
        bytes32 auditHash;
        uint256 score;        // COS × 10000 (e.g. 8500 = 0.8500)
        string ipfsCid;
        address auditor;
        uint256 timestamp;
        uint256 blockNumber;
    }

    // modelId => latest audit record
    mapping(string => AuditRecord) public latestAudit;

    // auditId => AuditRecord (full history)
    mapping(uint256 => AuditRecord) public auditHistory;

    // Events
    event AuditPublished(
        uint256 indexed auditId,
        string indexed modelId,
        bytes32 auditHash,
        uint256 score,
        string ipfsCid,
        address auditor
    );

    event VerifiedBadgeMinted(
        string indexed modelId,
        address indexed recipient,
        uint256 score
    );

    // Minimum COS to be "CATERYA Verified" (7000 = 0.70)
    uint256 public constant VERIFIED_THRESHOLD = 7000;

    constructor() Ownable(msg.sender) {}

    /**
     * @notice Publish an AI ethics audit result on-chain.
     * @param modelId    Identifier for the AI model
     * @param auditHash  SHA-256 hash of the full audit payload
     * @param score      CATERYA Open Score × 10000
     * @param ipfsCid    IPFS CID of the full audit log
     * @return auditId   Unique ID for this audit
     */
    function publishAudit(
        string calldata modelId,
        bytes32 auditHash,
        uint256 score,
        string calldata ipfsCid
    ) external returns (uint256 auditId) {
        require(score <= 10000, "Score must be <= 10000");
        require(bytes(modelId).length > 0, "Model ID required");

        _auditIds.increment();
        auditId = _auditIds.current();

        AuditRecord memory record = AuditRecord({
            modelId: modelId,
            auditHash: auditHash,
            score: score,
            ipfsCid: ipfsCid,
            auditor: msg.sender,
            timestamp: block.timestamp,
            blockNumber: block.number
        });

        latestAudit[modelId] = record;
        auditHistory[auditId] = record;

        emit AuditPublished(auditId, modelId, auditHash, score, ipfsCid, msg.sender);

        return auditId;
    }

    /**
     * @notice Check if a model is CATERYA Verified (COS >= 0.70).
     */
    function isVerified(string calldata modelId) external view returns (bool) {
        return latestAudit[modelId].score >= VERIFIED_THRESHOLD;
    }

    /**
     * @notice Get the latest Open Score for a model (as percentage × 100).
     */
    function getScore(string calldata modelId) external view returns (uint256) {
        return latestAudit[modelId].score;
    }

    /**
     * @notice Get full audit record for a model.
     */
    function getAudit(string calldata modelId) external view returns (AuditRecord memory) {
        return latestAudit[modelId];
    }

    /**
     * @notice Total number of audits published.
     */
    function totalAudits() external view returns (uint256) {
        return _auditIds.current();
    }
}

/**
 * @title CateryaBadge
 * @notice ERC-721 NFT for CATERYA Verified AI systems.
 * 
 * Soulbound-like: transfers restricted to preserve trust semantics.
 * Only models with COS >= 0.70 can mint a badge.
 */
contract CateryaBadge is ERC721, Ownable {
    using Counters for Counters.Counter;

    Counters.Counter private _tokenIds;
    CateryaRegistry public immutable registry;

    mapping(uint256 => string) public tokenModelId;
    mapping(string => uint256) public modelTokenId;

    event BadgeMinted(uint256 indexed tokenId, string indexed modelId, address indexed recipient);

    constructor(address registryAddress) 
        ERC721("CATERYA Verified Badge", "CVB") 
        Ownable(msg.sender) 
    {
        registry = CateryaRegistry(registryAddress);
    }

    /**
     * @notice Mint a CATERYA Verified Badge for a model.
     * Requires the model to have COS >= 0.70 on-chain.
     */
    function mintBadge(string calldata modelId, address recipient) external returns (uint256) {
        require(registry.isVerified(modelId), "Model not verified: COS < 0.70");
        require(modelTokenId[modelId] == 0, "Badge already minted for this model");

        _tokenIds.increment();
        uint256 tokenId = _tokenIds.current();

        _safeMint(recipient, tokenId);
        tokenModelId[tokenId] = modelId;
        modelTokenId[modelId] = tokenId;

        emit BadgeMinted(tokenId, modelId, recipient);
        return tokenId;
    }

    /**
     * @notice Override transfer to make badges soulbound (non-transferable).
     * Badges stay with the original deployer to preserve accountability.
     */
    function _update(
        address to,
        uint256 tokenId,
        address auth
    ) internal override returns (address) {
        address from = _ownerOf(tokenId);
        // Allow minting (from == 0) but block transfers
        require(from == address(0), "CateryaBadge: non-transferable");
        return super._update(to, tokenId, auth);
    }

    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        _requireOwned(tokenId);
        string memory modelId = tokenModelId[tokenId];
        uint256 score = registry.getScore(modelId);
        // Returns IPFS URI pointing to badge metadata
        return string(abi.encodePacked(
            "ipfs://caterya-badges/",
            modelId,
            "/",
            _uint2str(score)
        ));
    }

    function _uint2str(uint256 value) internal pure returns (string memory) {
        if (value == 0) return "0";
        uint256 temp = value;
        uint256 digits;
        while (temp != 0) { digits++; temp /= 10; }
        bytes memory buffer = new bytes(digits);
        while (value != 0) {
            digits--;
            buffer[digits] = bytes1(uint8(48 + uint256(value % 10)));
            value /= 10;
        }
        return string(buffer);
    }
}
