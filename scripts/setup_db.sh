# scripts/setup_db.sh
#!/bin/bash
echo "Setting up omnilingual MySQL database..."
mysql -u root -p < sql/schema.sql
echo "Done. Database 'omnilingual' is ready."