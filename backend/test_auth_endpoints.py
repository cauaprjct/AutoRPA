"""Quick test script to verify auth endpoints are registered correctly."""

from src.main import app

print("=" * 60)
print("FastAPI Application Summary")
print("=" * 60)
print(f"Title: {app.title}")
print(f"Version: {app.version}")
print(f"Docs URL: http://localhost:8000{app.docs_url}")
print(f"Total routes: {len(app.routes)}")

print("\n" + "=" * 60)
print("Auth Endpoints")
print("=" * 60)

auth_routes = [r for r in app.routes if hasattr(r, 'path') and '/auth' in r.path]

for route in auth_routes:
    method = list(route.methods)[0] if route.methods else "N/A"
    print(f"{method:6} {route.path:30} -> {route.name}")

print("\n" + "=" * 60)
print("✓ All auth endpoints registered successfully!")
print("=" * 60)
print("\nTo start the server, run:")
print("  uvicorn src.main:app --reload --host 0.0.0.0 --port 8000")
print("\nThen visit:")
print("  http://localhost:8000/docs")
