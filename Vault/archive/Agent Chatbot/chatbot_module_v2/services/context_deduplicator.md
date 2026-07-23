# context_deduplicator.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\context_deduplicator.py`

## Imports
- `typing`
- `hashlib`

## Classes
- `ContextDeduplicator`

## Functions
- `deduplicate`

## Source Code
```python
from typing import List, Dict, Any
import hashlib

class ContextDeduplicator:
    """
    Removes duplicate products, specifications, sources, and paragraphs.
    Merges information.
    """
    
    def deduplicate(self, contexts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        unique_contexts = []
        seen_content_hashes = set()
        
        # We can also merge by entity/product
        merged_specs = {}
        
        for ctx in contexts:
            content = ctx.get('content', '').strip()
            if not content:
                continue
                
            content_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
            if content_hash in seen_content_hashes:
                continue
                
            seen_content_hashes.add(content_hash)
            
            # Simple heuristic for merging specification data
            product = ctx.get('product')
            if product and 'specifications' in ctx:
                if product not in merged_specs:
                    merged_specs[product] = ctx
                else:
                    # Merge logic
                    for key, val in ctx['specifications'].items():
                        if key not in merged_specs[product]['specifications']:
                            merged_specs[product]['specifications'][key] = val
                    
                    # Merge sources
                    existing_sources = set(merged_specs[product].get('sources', []))
                    new_sources = ctx.get('sources', [])
                    if isinstance(new_sources, str):
                        new_sources = [new_sources]
                    existing_sources.update(new_sources)
                    merged_specs[product]['sources'] = list(existing_sources)
            else:
                unique_contexts.append(ctx)
                
        # Add back merged specs
        for product, merged_ctx in merged_specs.items():
            unique_contexts.append(merged_ctx)
            
        return unique_contexts

```
