/**
 * IntentService — Intent Detection module for WeaveBot
 *
 * Analyzes user messages and returns:
 *   { intent, confidence, entities }
 *
 * Does NOT access the database.
 * Does NOT generate responses.
 * Pure intent classification + entity extraction.
 *
 * This module is consumed by ChatService and will later feed
 * into the Action Router once database integration is ready.
 */

// ─── Supported Intents ───────────────────────────────────

const INTENTS = {
  LIST_ORDERS:              'list_orders',
  TRACK_ORDER:              'track_order',
  CUSTOMER_ORDERS:          'customer_orders',
  PRODUCTION_SUMMARY:       'production_summary',
  PENDING_ORDERS:           'pending_orders',
  COMPLETED_ORDERS:         'completed_orders',
  PENDING_QC:               'pending_qc',
  PACKING_STATUS:           'packing_status',
  DISPATCH_STATUS:          'dispatch_status',
  SEARCH_INVOICE:           'search_invoice',
  SEARCH_DELIVERY_CHALLAN:  'search_delivery_challan',
  SEARCH_YARN_RETURN:       'search_yarn_return',
  SEARCH_PURCHASE_ORDER:    'search_purchase_order',
  RUNNING_LOOMS:            'running_looms',
  IDLE_LOOMS:               'idle_looms',
  WORKFLOW_HELP:            'workflow_help',
  HELP:                     'help',
  UNKNOWN:                  'unknown',
};

// ─── Pattern Definitions ─────────────────────────────────
//
// Each entry: { intent, confidence, patterns }
//   - patterns: array of RegExp
//   - confidence: base confidence when this pattern matches
//     Higher = more specific pattern (e.g. with an entity ID).
//     Overridden to 0.99 when a specific entity is extracted.

const INTENT_RULES = [

  // ── List All Orders ───────────────────────────────────
  // MUST come before CUSTOMER_ORDERS to accurately capture exact "list all orders" commands

  {
    intent: INTENTS.LIST_ORDERS,
    confidence: 0.96, // Higher confidence than CUSTOMER_ORDERS
    patterns: [
      /^(?:show|list|display|get|view)\s+(?:all\s+)?(?:the\s+)?orders?$/i,
      /^(?:all\s+)?orders?$/i,
      /^orders?\s*(?:list|overview)$/i,
      /^show\s*orders$/i,
      /^list\s*orders$/i,
      /^all\s*orders$/i,
      /^order\s*list$/i,
      /^list\s*designs?$/i,
      /^show\s*(?:all\s+)?(?:the\s+)?designs?$/i,
      /^show\s+every\s+order$/i,
      /^get\s+all\s+orders$/i,
      /^view\s+all\s+orders$/i,
      /^display\s+all\s+orders$/i,
      /^show\s+order\s+list$/i,
    ],
  },

  // ── Customer-filtered Orders ──────────────────────────

  {
    intent: INTENTS.CUSTOMER_ORDERS,
    confidence: 0.95,
    patterns: [
      /(?:list|show|display|get|view|find)\s+(?:all\s+)?orders?\s+(?:from|for|of|by|belonging\s+to)\s+(.+)/i,
      /(?:list|show|display|get|view|find)\s+(?!all\s+the|all)(.+?)\s+orders/i,
      /orders?\s+(?:from|for|of|by)\s+(.+)/i,
      /how\s+many\s+orders?\s+(?:does|do|has|have|for|from)\s+(.+?)(?:\s+have)?$/i,
      /count\s+orders?\s+(?:from|for|of|by)\s+(.+)/i,
    ],
  },

  {
    intent: INTENTS.PENDING_ORDERS,
    confidence: 0.92,
    patterns: [
      /(?:pending|incomplete|unfinished|open|delayed|overdue|late)\s*(?:the\s+)?orders?/i,
      /orders?\s*(?:pending|in\s*progress|behind\s*schedule)/i,
      /orders?\s*not\s*(?:done|finished|completed)/i,
    ],
  },

  {
    intent: INTENTS.COMPLETED_ORDERS,
    confidence: 0.92,
    patterns: [
      /(?:completed|finished|delivered|fulfilled|done)\s*(?:the\s+)?orders?/i,
      /orders?\s*(?:completed|finished|done|ready)/i,
    ],
  },

  // ── Production ─────────────────────────────────────────

  {
    intent: INTENTS.PRODUCTION_SUMMARY,
    confidence: 0.93,
    patterns: [
      /today'?s?\s*production/i,
      /production\s*today/i,
      /current\s*production/i,
      /daily\s*production/i,
      /production\s*summary/i,
      /production\s*report/i,
      /production\s*status/i,
      /production\s*overview/i,
      /how\s*(much|many)\s*(is\s*)?produc/i,
      /meters?\s*completed/i,
      /how\s*many\s*meters/i,
      /mtrs?\s*(done|completed|produced)/i,
      /production\s*meters/i,
      /total\s*production/i,
    ],
  },

  // ── Quality Control ────────────────────────────────────

  {
    intent: INTENTS.PENDING_QC,
    confidence: 0.93,
    patterns: [
      /pending\s*qc/i,
      /qc\s*pending/i,
      /quality\s*check/i,
      /quality\s*control/i,
      /awaiting\s*qc/i,
      /qc\s*status/i,
      /inspection\s*pending/i,
      /fabric\s*inspection/i,
      /qc\s*report/i,
      /quality\s*report/i,
    ],
  },

  // ── Packing ────────────────────────────────────────────

  {
    intent: INTENTS.PACKING_STATUS,
    confidence: 0.92,
    patterns: [
      /packing\s*status/i,
      /packing\s*progress/i,
      /pack(ed|ing)\s*orders?/i,
      /orders?\s*pack(ed|ing)/i,
      /ready\s*(for|to)\s*pack/i,
      /packing\s*list/i,
      /packing\s*pending/i,
    ],
  },

  // ── Dispatch ───────────────────────────────────────────

  {
    intent: INTENTS.DISPATCH_STATUS,
    confidence: 0.92,
    patterns: [
      /dispatch\s*status/i,
      /dispatch\s*overview/i,
      /shipping\s*status/i,
      /dispatch/i,
      /shipment\s*status/i,
      /delivery\s*status/i,
      /ready\s*(for|to)\s*dispatch/i,
      /in\s*transit/i,
      /shipped\s*orders?/i,
    ],
  },

  // ── Document Search ────────────────────────────────────

  {
    intent: INTENTS.SEARCH_INVOICE,
    confidence: 0.95,
    patterns: [
      /search\s*invoice/i,
      /find\s*invoice/i,
      /invoice\s*(inv[- ]?\d+|#?\d{3,})/i,
      /inv[- ]?\d+/i,
      /look\s*up\s*invoice/i,
      /show\s*invoice/i,
      /get\s*invoice/i,
      /invoice\s*details?/i,
      /invoice\s*search/i,
    ],
  },

  {
    intent: INTENTS.SEARCH_DELIVERY_CHALLAN,
    confidence: 0.95,
    patterns: [
      /delivery\s*challan/i,
      /search\s*(delivery\s*)?challan/i,
      /find\s*(delivery\s*)?challan/i,
      /challan\s*(dc[- ]?\d+|#?\d{3,})/i,
      /dc[- ]?\d+/i,
      /show\s*(delivery\s*)?challan/i,
      /challan\s*details?/i,
      /challan\s*search/i,
    ],
  },

  {
    intent: INTENTS.SEARCH_YARN_RETURN,
    confidence: 0.94,
    patterns: [
      /yarn\s*return/i,
      /return\s*slip/i,
      /yarn\s*return\s*slip/i,
      /search\s*yarn\s*return/i,
      /find\s*yarn\s*return/i,
      /yrs[- ]?\d+/i,
      /show\s*yarn\s*return/i,
      /yarn\s*slip/i,
    ],
  },

  {
    intent: INTENTS.SEARCH_PURCHASE_ORDER,
    confidence: 0.94,
    patterns: [
      /purchase\s*order/i,
      /search\s*p\.?o\.?/i,
      /find\s*p\.?o\.?/i,
      /p\.?o\.?\s*(po[- ]?\d+|#?\d{3,})/i,
      /po[- ]?\d+/i,
      /show\s*purchase\s*order/i,
      /show\s*p\.?o\.?/i,
      /p\.?o\.?\s*details?/i,
      /search\s*purchase/i,
    ],
  },

  // ── Looms ──────────────────────────────────────────────

  {
    intent: INTENTS.RUNNING_LOOMS,
    confidence: 0.92,
    patterns: [
      /running\s*looms?/i,
      /active\s*looms?/i,
      /loom\s*status/i,
      /looms?\s*running/i,
      /looms?\s*active/i,
      /which\s*looms?\s*(are\s*)?running/i,
      /how\s*many\s*looms?\s*(are\s*)?running/i,
      /loom\s*report/i,
      /loom\s*overview/i,
    ],
  },

  {
    intent: INTENTS.IDLE_LOOMS,
    confidence: 0.93,
    patterns: [
      /idle\s*looms?/i,
      /looms?\s*idle/i,
      /stopped\s*looms?/i,
      /looms?\s*stopped/i,
      /which\s*looms?\s*(are\s*)?idle/i,
      /which\s*loom\s*is\s*idle/i,
      /free\s*looms?/i,
      /available\s*looms?/i,
      /looms?\s*(not|aren'?t)\s*running/i,
      /inactive\s*looms?/i,
    ],
  },

  // ── Help / Workflow ────────────────────────────────────

  {
    intent: INTENTS.WORKFLOW_HELP,
    confidence: 0.90,
    patterns: [
      /production\s*workflow/i,
      /weaving\s*workflow/i,
      /explain\s*(the\s*)?workflow/i,
      /manufacturing\s*process/i,
      /weaving\s*process/i,
      /order\s*workflow/i,
      /how\s*does\s*(the\s*)?(weaving|production|manufacturing)\s*(process\s*)?work/i,
      /explain\s*(the\s*)?(weaving|production|manufacturing)/i,
      /workflow\s*steps?/i,
      /show\s*workflow/i,
    ],
  },

  {
    intent: INTENTS.HELP,
    confidence: 0.88,
    patterns: [
      /^help$/i,
      /what\s*can\s*you\s*do/i,
      /capabilities/i,
      /^hi$/i,
      /^hello$/i,
      /^hey$/i,
      /good\s*(morning|afternoon|evening)/i,
      /how\s*can\s*you\s*help/i,
      /what\s*do\s*you\s*do/i,
      /features/i,
      /show\s*help/i,
      /menu/i,
    ],
  },
];

// ─── Entity Extraction ───────────────────────────────────

const ENTITY_PATTERNS = {
  designNo: [
    // "design no D1001", "design no. D1001", "design number D1001"
    /design\s*(?:no\.?|number)\s*(\S+)/i,
    // Alphanumeric IDs like D1001, DES-4412, DSN1001 (at least 1 letter + digits)
    /\b([A-Z]{1,4}[- ]?\d{2,})\b/i,
  ],
  invoiceNumber:  [
    /\b(inv[- ]?\d{3,})\b/i,
    /\binvoice\s+#?(\d{3,})\b/i,
  ],
  challanNumber:  [
    /\b(dc[- ]?\d{3,})\b/i,
    /\bchallan\s+#?(\d{3,})\b/i,
  ],
  purchaseOrderNumber: [
    /\b(po[- ]?\d{3,})\b/i,
    /\bpurchase\s*order\s+#?(\d{3,})\b/i,
  ],
  yarnReturnNumber: [
    /\b(yrs[- ]?\d{3,})\b/i,
    /\byarn\s*return\s*slip?\s+#?(\d{3,})\b/i,
  ],
  loomNumber: [
    /\b(l[- ]?\d{1,3})\b/i,
    /\bloom\s+#?(\d{1,3})\b/i,
  ],
  customerName: [
    // "orders from Export-1", "orders for ABC Textiles"
    /(?:orders?|designs?)\s+(?:from|for|of|by)\s+(.+?)$/i,
    // "Export-1 orders"
    /^(.+?)\s+orders?$/i,
    // "customer Export-1", "buyer ABC Textiles"
    /(?:customer|buyer|party|client)\s+(?:name\s+)?(?:is\s+)?["']?(.+?)["']?$/i,
    // "how many orders does Export-1 have"
    /how\s+many\s+orders?\s+(?:does|do|has|have)\s+(.+?)(?:\s+have)?$/i,
  ],
};

/**
 * Normalize extracted entity values to a consistent format.
 */
function normalizeEntity(key, rawValue) {
  if (!rawValue) return null;

  switch (key) {
    case 'designNo':
      // Keep the Design No. as-is (preserving original casing from DB)
      // Just clean up extra whitespace
      return rawValue.trim().replace(/\s+/g, '');

    case 'invoiceNumber': {
      const cleaned = rawValue.replace(/[-\s]/g, '').toUpperCase();
      return cleaned.startsWith('INV') ? cleaned : `INV${cleaned}`;
    }

    case 'challanNumber': {
      const cleaned = rawValue.replace(/[-\s]/g, '').toUpperCase();
      return cleaned.startsWith('DC') ? cleaned : `DC${cleaned}`;
    }

    case 'purchaseOrderNumber': {
      const cleaned = rawValue.replace(/[-\s]/g, '').toUpperCase();
      return cleaned.startsWith('PO') ? cleaned : `PO${cleaned}`;
    }

    case 'yarnReturnNumber': {
      const cleaned = rawValue.replace(/[-\s]/g, '').toUpperCase();
      return cleaned.startsWith('YRS') ? cleaned : `YRS${cleaned}`;
    }

    case 'loomNumber': {
      const cleaned = rawValue.replace(/[-\s]/g, '').toUpperCase();
      return cleaned.startsWith('L') ? `L-${cleaned.replace(/^L/i, '')}` : `L-${cleaned}`;
    }

    case 'customerName':
      // Preserve original casing but trim
      return rawValue.trim();

    default:
      return rawValue.trim();
  }
}

/**
 * Extract Design No. entity specifically from the message.
 * This is called after intent detection to get the correct entity.
 */
function extractDesignNo(message) {
  // Try "design no" pattern first (highest specificity)
  const designNoMatch = message.match(/design\s*(?:no\.?|number)\s*(\S+)/i);
  if (designNoMatch) {
    return normalizeEntity('designNo', designNoMatch[1]);
  }

  // Try to find a standalone alphanumeric ID
  // Only match if the context suggests a Design No. (not an invoice/challan/PO/YRS/loom)
  const words = message.replace(/[.,?!:;()[\]{}"']/g, '').trim().split(/\s+/);
  for (const word of words) {
    const upper = word.toUpperCase();
    // Skip known document prefixes
    if (/^(INV|DC|PO|YRS|L)\d/i.test(upper)) continue;
    // Skip pure numbers
    if (/^\d+$/.test(upper)) continue;
    // Skip common words
    if (/^(THE|FOR|FROM|WITH|SHOW|TRACK|FIND|GET|VIEW|CHECK|DISPLAY|LIST|ALL|ORDER|ORDERS|DESIGN|NO|NUMBER|DETAILS|STATUS|IS|WHERE|OF)$/i.test(word)) continue;
    // Match alphanumeric IDs (1-4 letters followed by digits, or digits followed by letters)
    if (/^[A-Z]{1,4}[-]?\d{2,}$/i.test(word) || /^\d{2,}[-]?[A-Z]{1,4}$/i.test(word)) {
      return normalizeEntity('designNo', word);
    }
  }

  return null;
}

/**
 * Extract customer name from messages with customer filter intent.
 */
function extractCustomerName(message) {
  // "list orders from Export-1" / "show orders for ABC Textiles"
  let match = message.match(/(?:list|show|display|get|view|find)\s+(?:all\s+)?orders?\s+(?:from|for|of|by|belonging\s+to)\s+(.+)/i);
  if (match) return match[1].trim();

  // "Export-1 orders" / "ABC Textiles orders"
  match = message.match(/^(.+?)\s+orders?$/i);
  if (match) {
    const name = match[1].trim();
    // Make sure it's not a keyword like "all", "pending", "completed", etc.
    if (!/^(all|show|list|display|get|view|find|pending|completed|finished|delayed|overdue|done|open|list\s+all\s+the|show\s+all\s+the)\s*$/i.test(name)) {
      return name;
    }
  }

  // "how many orders does Export-1 have"
  match = message.match(/how\s+many\s+orders?\s+(?:does|do|has|have)\s+(.+?)(?:\s+have)?$/i);
  if (match) return match[1].trim();

  // "orders from Export-1"
  match = message.match(/orders?\s+(?:from|for|of|by)\s+(.+)/i);
  if (match) return match[1].trim();

  // "count orders from Export-1"
  match = message.match(/count\s+orders?\s+(?:from|for|of|by)\s+(.+)/i);
  if (match) return match[1].trim();

  return null;
}

/**
 * Extract all entities from the input message.
 * Returns an object with only the entities that were found.
 */
function extractEntities(message) {
  const entities = {};

  // Check for document-specific entities first (higher priority since they have clear prefixes)
  for (const entityKey of ['invoiceNumber', 'challanNumber', 'purchaseOrderNumber', 'yarnReturnNumber', 'loomNumber']) {
    const patterns = ENTITY_PATTERNS[entityKey];
    for (const pattern of patterns) {
      const match = message.match(pattern);
      if (match) {
        const raw = match[1] || match[0];
        const normalized = normalizeEntity(entityKey, raw);
        if (normalized) {
          entities[entityKey] = normalized;
          break;
        }
      }
    }
  }

  return entities;
}

// ─── Follow-up Detection ─────────────────────────────────

/**
 * Detect follow-up intents using conversation context.
 * E.g. after tracking D1001, asking "how many meters?" should
 * resolve to production_summary with the previous design no.
 */
function detectFollowUp(message, context) {
  if (!context || !context.lastIntent) return null;

  const trimmed = message.trim().toLowerCase();

  // After track_order → asking about meters / progress / status / stage
  if (context.lastIntent === 'track_order' && context.lastDesignNo) {
    if (/meters?|mtrs?|complet|progress|how\s*much|how\s*many/i.test(trimmed)) {
      return {
        intent: INTENTS.PRODUCTION_SUMMARY,
        confidence: 0.85,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
    if (/(?:current|what)\s*(?:is\s*)?(?:the\s*)?stage|what\s*stage/i.test(trimmed)) {
      return {
        intent: INTENTS.TRACK_ORDER,
        confidence: 0.85,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
    if (/next\s*stage/i.test(trimmed)) {
      return {
        intent: INTENTS.TRACK_ORDER,
        confidence: 0.85,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
    if (/qc|quality|inspect/i.test(trimmed)) {
      return {
        intent: INTENTS.PENDING_QC,
        confidence: 0.82,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
    if (/dispatch|ship|deliver/i.test(trimmed)) {
      return {
        intent: INTENTS.DISPATCH_STATUS,
        confidence: 0.82,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
    if (/pack/i.test(trimmed)) {
      return {
        intent: INTENTS.PACKING_STATUS,
        confidence: 0.80,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
  }

  // After customer_orders or list_orders → asking about specific item
  if ((context.lastIntent === 'customer_orders' || context.lastIntent === 'list_orders') && context.lastDesignNo) {
    if (/first\s*one|show\s*(the\s*)?first|#?\s*1\b/i.test(trimmed)) {
      return {
        intent: INTENTS.TRACK_ORDER,
        confidence: 0.82,
        entities: { designNo: context.lastDesignNo },
        isFollowUp: true,
      };
    }
  }

  // After search_invoice → asking "who is the customer?" etc.
  if (context.lastIntent === 'search_invoice') {
    if (/customer|buyer|party|who/i.test(trimmed)) {
      return {
        intent: INTENTS.SEARCH_INVOICE,
        confidence: 0.78,
        entities: {},
        isFollowUp: true,
      };
    }
  }

  return null;
}

/**
 * Normalizes text for better intent matching by:
 * - converting to lowercase
 * - removing common punctuation (keeping alphanumeric, spaces, and hyphens)
 * - replacing multiple spaces with a single space
 * - trimming whitespace
 */
function normalizeText(text) {
  if (!text) return '';
  return text
    .toLowerCase()
    .replace(/[.,?!:;()[\]{}"']/g, '') // Remove punctuation (keep hyphens for customer names like Export-1)
    .replace(/\s+/g, ' ')              // Ignore extra spaces
    .trim();                           // Trim whitespace
}

// ─── Core Detection ──────────────────────────────────────

/**
 * Detect intent from a user message.
 *
 * @param {string} message     — the user's input text
 * @param {object} [context]   — conversation context from ConversationManager
 * @returns {{ intent: string, confidence: number, entities: object }}
 */
function detectIntent(message, context = {}) {
  const normalized = normalizeText(message);
  if (!normalized) {
    return { intent: INTENTS.UNKNOWN, confidence: 0.0, entities: {} };
  }

  // Generic list commands are never customer names. Resolve them before the
  // broad customer-order rules get a chance to extract command words.
  if (/^(?:show|list|display|get|view)\s+(?:all\s+)?(?:the\s+)?orders?$|^(?:all\s+)?orders?$|^orders?\s+(?:list|overview)$/i.test(normalized)) {
    return { intent: INTENTS.LIST_ORDERS, confidence: 0.99, entities: {} };
  }

  // 1. Extract document entities (invoices, challans, POs, yarn returns)
  const entities = extractEntities(message);

  // 2. Try pattern-based matching
  let bestMatch = null;

  for (const rule of INTENT_RULES) {
    for (const pattern of rule.patterns) {
      if (pattern.test(normalized)) {
        let confidence = rule.confidence;

        if (!bestMatch || confidence > bestMatch.confidence) {
          bestMatch = {
            intent: rule.intent,
            confidence,
            entities: { ...entities },
          };
        }
        break; // Matched this rule, move to next
      }
    }
  }

  // 3. If we matched an intent, enrich with entities
  if (bestMatch) {
    // For TRACK_ORDER intent, extract the Design No.
    if (bestMatch.intent === INTENTS.TRACK_ORDER) {
      const designNo = extractDesignNo(message);
      if (designNo) {
        bestMatch.entities.designNo = designNo;
        bestMatch.confidence = Math.min(bestMatch.confidence + 0.04, 0.99);
      }
    }

    // For CUSTOMER_ORDERS intent, extract the customer name
    if (bestMatch.intent === INTENTS.CUSTOMER_ORDERS) {
      const customerName = extractCustomerName(normalized);
      if (customerName) {
        bestMatch.entities.customerName = customerName;
        bestMatch.confidence = Math.min(bestMatch.confidence + 0.04, 0.99);
      }
    }

    return bestMatch;
  }

  // 4. Try follow-up detection using conversation context
  const followUp = detectFollowUp(normalized, context);
  if (followUp) {
    return followUp;
  }

  // 5. Entity-only fallback — if we extracted an entity but no intent matched,
  //    infer intent from the entity type
  const inferred = inferIntentFromEntities(entities);
  if (inferred) {
    return inferred;
  }

  // 6. Try to extract a Design No. as a standalone fallback
  const designNo = extractDesignNo(message);
  if (designNo) {
    return {
      intent: INTENTS.TRACK_ORDER,
      confidence: 0.75,
      entities: { designNo },
    };
  }

  // 7. Unknown
  return {
    intent: INTENTS.UNKNOWN,
    confidence: 0.30,
    entities,
  };
}

// ─── Helpers ─────────────────────────────────────────────


/**
 * If no intent pattern matched but we extracted entities,
 * infer the most likely intent from the entity types found.
 */
function inferIntentFromEntities(entities) {
  if (Object.keys(entities).length === 0) return null;

  if (entities.designNo) {
    return {
      intent: INTENTS.TRACK_ORDER,
      confidence: 0.80,
      entities,
    };
  }
  if (entities.invoiceNumber) {
    return {
      intent: INTENTS.SEARCH_INVOICE,
      confidence: 0.80,
      entities,
    };
  }
  if (entities.challanNumber) {
    return {
      intent: INTENTS.SEARCH_DELIVERY_CHALLAN,
      confidence: 0.80,
      entities,
    };
  }
  if (entities.purchaseOrderNumber) {
    return {
      intent: INTENTS.SEARCH_PURCHASE_ORDER,
      confidence: 0.80,
      entities,
    };
  }
  if (entities.yarnReturnNumber) {
    return {
      intent: INTENTS.SEARCH_YARN_RETURN,
      confidence: 0.80,
      entities,
    };
  }
  if (entities.loomNumber) {
    return {
      intent: INTENTS.RUNNING_LOOMS,
      confidence: 0.75,
      entities,
    };
  }

  return null;
}

// ─── Public API ──────────────────────────────────────────

const intentService = {
  /**
   * Analyze a user message and return intent + entities.
   *
   * @param {string} message   — user input
   * @param {object} [context] — conversation context (lastIntent, lastDesignNo, etc.)
   * @returns {{ intent: string, confidence: number, entities: object }}
   */
  analyze(message, context = {}) {
    return detectIntent(message, context);
  },

  /** All supported intent constants */
  INTENTS,
};

export default intentService;
