filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Find Stage 10 block and add Neo4j MERGE write-back after build()
old_stage10 = '''        entities, relationships = self.graph_builder.build(products)
        yield log(
            f"Knowledge graph: {len(entities)} entities, "
            f"{len(relationships)} relationships indexed",
            "ok",
        )'''

new_stage10 = '''        entities, relationships = self.graph_builder.build(products)
        yield log(
            f"Knowledge graph: {len(entities)} entities, "
            f"{len(relationships)} relationships indexed",
            "ok",
        )

        # ── Neo4j Write-Back: Persist web-crawled data via MERGE (idempotent) ──
        # This ensures that the next identical query hits Neo4j directly (Tier 1).
        if products:
            merged_count = 0
            try:
                for product in products:
                    name = getattr(product, "product_name", None) or getattr(product, "name", None) or "Unknown"
                    mfr = getattr(product, "manufacturer", None) or getattr(product, "oem", None) or ""
                    gvw = getattr(product, "gvw", None) or ""
                    payload = getattr(product, "payload_capacity", None) or ""
                    fuel = getattr(product, "fuel_type", None) or ""
                    price = str(getattr(product, "price", None) or "")
                    # Use MERGE so it\'s idempotent — running twice won\'t create duplicates
                    cypher = """
MERGE (p:Product {name: $name, manufacturer: $manufacturer})
ON CREATE SET
    p.gvw = $gvw,
    p.payload = $payload,
    p.fuel_type = $fuel,
    p.ex_showroom_price = $price,
    p.source = "web_crawl",
    p.ingested_at = datetime()
ON MATCH SET
    p.gvw = CASE WHEN p.gvw IS NULL OR p.gvw = "" THEN $gvw ELSE p.gvw END,
    p.payload = CASE WHEN p.payload IS NULL OR p.payload = "" THEN $payload ELSE p.payload END,
    p.ex_showroom_price = CASE WHEN p.ex_showroom_price IS NULL THEN $price ELSE p.ex_showroom_price END,
    p.last_updated = datetime()
RETURN p.name AS merged
"""
                    await self.graph_db.execute_write(cypher, {
                        "name": name,
                        "manufacturer": mfr,
                        "gvw": str(gvw),
                        "payload": str(payload),
                        "fuel": fuel,
                        "price": price,
                    })
                    merged_count += 1
                yield log(f"Neo4j write-back: {merged_count} product(s) MERGEd into graph (available for next query)", "ok")
            except Exception as _neo_exc:
                yield log(f"Neo4j write-back skipped: {_neo_exc!s:.80}", "warn")'''

if old_stage10 in content:
    content = content.replace(old_stage10, new_stage10)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: Added Neo4j MERGE write-back after Stage 10")
else:
    # try normalized
    import re
    # Check if we can find the key lines
    if "entities, relationships = self.graph_builder.build(products)" in content:
        print("FOUND build line, but context mismatch. Showing surrounding lines:")
        idx = content.index("entities, relationships = self.graph_builder.build(products)")
        print(repr(content[idx-50:idx+300]))
    else:
        print("FAIL: Could not locate stage 10 block")
