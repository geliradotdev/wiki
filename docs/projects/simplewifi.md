
# Mariab DB
# Create persistent storage

docker volume create radius-mariadb-data

# Create a Docker network for the upcoming containers

docker network create radius-net

# run mariadb
docker run -d \
  --name radius-mariadb \
  --network radius-net \
  --restart unless-stopped \
  -e MARIADB_ROOT_PASSWORD='admin' \
  -e MARIADB_DATABASE='radius' \
  -e MARIADB_USER='radius' \
  -e MARIADB_PASSWORD='admin' \
  -v radius-mariadb-data:/var/lib/mysql \
  mariadb:11.4

# check logs
docker logs radius-mariadb

# test db connection
docker exec -it radius-mariadb mariadb -u radius -p radius



# FreeRADIUS

docker pull freeradius/freeradius-server:latest

# Create FreeRADIUS configuration directory
mkdir -p ~/radius-stack/freeradius
cd ~/radius-stack/freeradius

# Extract the default configuration
docker create --name radius-config freeradius/freeradius-server:latest


# Copy the configuration
docker cp radius-config:/etc/raddb ./raddb

# Remove the temporary container

docker rm radius-config

# Verify MariaDB SQL driver
docker run --rm --entrypoint sh freeradius/freeradius-server:latest -c \
'find /usr/lib -name "rlm_sql_mysql.so" 2>/dev/null'

## expected output:
/usr/lib/freeradius/rlm_sql_mysql.so



# Remove the incorrect symlink
cd ~/radius-stack/freeradius


# Create temporary container
rm raddb

docker create --name radius-config freeradius/freeradius-server:latest


# Copy the actual configuration directory
docker cp radius-config:/etc/freeradius ./raddb

# Remove temporary container
docker rm radius-config


# Verify
ls -lah ~/radius-stack/freeradius/raddb/

# You should now see actual configuration directories

mods-available/
mods-enabled/
mods-config/
sites-available/
sites-enabled/
clients.conf
radiusd.conf


# Enable SQL module && Create SQL module symlink
cd ~/radius-stack/freeradius/raddb/mods-enabled

ln -s ../mods-available/sql sql


# Verify
ls -l sql

Expected:
sql -> ../mods-available/sql


# Edit SQL configuration

nano ~/radius-stack/freeradius/raddb/mods-available/sql

# Find and configure these settings

driver = "rlm_sql_mysql"
dialect = "mysql"

server = "radius-mariadb"
port = 3306
login = "radius"
password = "admin"
radius_db = "radius"

read_clients = yes

mysql {
    # tls {
    #     ca_file = "/etc/ssl/certs/my_ca.crt"
    #     ca_path = "/etc/ssl/certs/"
    #     certificate_file = "/etc/ssl/certs/private/client.crt"
    #     private_key_file = "/etc/ssl/certs/private/client.key"
    #     ...
    #     tls_required = yes
    # }
}
# Check SQL module configuration

grep -nE 'driver =|dialect =|server =|port =|login =|password =|radius_db =|read_clients =' \
~/radius-stack/freeradius/raddb/mods-available/sql


# Verify Docker network

docker network inspect radius-net


# Run this to confirm the schema file exists
ls -l ~/radius-stack/freeradius/raddb/mods-config/sql/main/mysql/schema.sql

# If the file exists, copy it into MariaDB
docker cp ~/radius-stack/freeradius/raddb/mods-config/sql/main/mysql/schema.sql radius-mariadb:/tmp/radius-schema.sql

# Import it
docker exec -it radius-mariadb sh -c 'mariadb -u radius -p radius < /tmp/radius-schema.sql'

# Verify the import
docker exec -it radius-mariadb mariadb -u radius -p radius -e "SHOW TABLES;"



# check whether the file exists and its permissions
ls -l /root/radius-stack/freeradius/raddb/mods-config/preprocess/

# lso check the file directly
ls -l /root/radius-stack/freeradius/raddb/mods-config/preprocess/huntgroups

# make the file readable
chmod 644 /root/radius-stack/freeradius/raddb/mods-config/preprocess/huntgroups
chmod 644 /root/radius-stack/freeradius/raddb/mods-config/preprocess/hints
chmod 644 /root/radius-stack/freeradius/raddb/mods-config/files/*
chmod 644 /root/radius-stack/freeradius/raddb/certs/*.pem



# validate the FreeRADIUS configuration before launching the container

docker run --rm --network radius-net \
  -v /root/radius-stack/freeradius/raddb:/etc/freeradius:ro \
  freeradius/freeradius-server:latest -XC

expected output:
Configuration appears to be OK


# FreeRADIUS container

docker run -d \
  --name freeradius \
  --network radius-net \
  --restart unless-stopped \
  -p 1812:1812/udp \
  -p 1813:1813/udp \
  -v /root/radius-stack/freeradius/raddb:/etc/freeradius \
  freeradius/freeradius-server:latest

# check its status
docker ps
docker logs --tail 50 freeradius

docker logs freeradius 2>&1 | grep -Ei 'sql|error|fail|ready'
docker ps --filter name=freeradius


# Check SQL module status
docker exec freeradius sh -c 'freeradius -XC 2>&1 | tail -30'

# enable SQL in the default virtual server

nano /root/radius-stack/freeradius/raddb/sites-enabled/default

remove - in 
authorized {

}
accounting {

}
post-auth {

}


# Enable SQL in inner-tunnel

authorize {
  sql
}

# Validate configuration
docker run --rm --network radius-net \
  -v /root/radius-stack/freeradius/raddb:/etc/freeradius:ro \
  freeradius/freeradius-server:latest -XC

expected output:
Configuration appears to be OK


# Restart FreeRADIUS
docker restart freeradius

# look for errors if not then okay
docker logs --tail 100 freeradius

# Create a test RADIUS user
docker exec -it radius-mariadb mariadb -u radius -p radius

INSERT INTO radcheck (username, attribute, op, value)
VALUES ('testuser', 'Cleartext-Password', ':=', 'testpass');

# verify user
SELECT * FROM radcheck WHERE username = 'testuser';

# test radius connection
apt install freeradius-utils -y

radtest testuser testpass 127.0.0.1 0 testing123

# Expected successful response:
Received Access-Accept




# diagnostics; Run FreeRADIUS in debug mode.


# First, stop the existing container:
docker stop freeradius


# start it interactively:
docker run --rm -it \
  --network radius-net \
  -p 1812:1812/udp \
  -p 1813:1813/udp \
  -v /root/radius-stack/freeradius/raddb:/etc/freeradius \
  freeradius/freeradius-server:latest -X



Keep that terminal open.

Open a second SSH terminal and execute:
radtest testuser testpass 127.0.0.1 0 testing123

Then return to the first terminal.


# Identified Unknown RADIUS client

# Edit clients.conf
Stop debug mode using Ctrl+C.

nano /root/radius-stack/freeradius/raddb/clients.conf

# Add this at the bottom:
client docker-host {
    ipaddr = 172.18.0.1
    secret = testing123
    shortname = docker-host
}


# Validate configuration
docker run --rm --network radius-net \
  -v /root/radius-stack/freeradius/raddb:/etc/freeradius:ro \
  freeradius/freeradius-server:latest -XC

# expected output
Configuration appears to be OK

# Restart FreeRADIUS

docker start freeradius

# Test authentication again
radtest testuser testpass 127.0.0.1 0 testing123

# Expected:
Received Access-Accept



Run an accounting test:
radclient -x 127.0.0.1:1813 acct testing123


Enter this request:
User-Name = "testuser"
Acct-Status-Type = Start
Acct-Session-Id = "TEST001"
NAS-IP-Address = 127.0.1.1
NAS-Port = 0


Finish input with Ctrl+D.

Then check MariaDB:
docker exec -it radius-mariadb mariadb -u radius -p radius


SELECT username, acctsessionid, acctstarttime
FROM radacct;


Expected: a record for testuser with session ID TEST001.


# Install daloRADIUS prerequisites

cd /root/radius-stack
git clone https://github.com/lirantal/daloradius.git daloradius
cd daloradius

docker build -t daloradius-web .

cd /root/radius-stack/daloradius
ls contrib/db


cd /root/radius-stack/daloradius
docker exec -i radius-mariadb mariadb -uradius -padmin radius < contrib/db/mariadb-daloradius.sql



# 
docker exec radius-mariadb mariadb -uradius -padmin radius -e "SHOW TABLES;"

expected output: 

root@debian:~/radius-stack/daloradius# docker exec radius-mariadb mariadb -uradius -padmin radius -e "SHOW TABLES;"
Tables_in_radius
batch_history
billing_history
billing_merchant
billing_paypal
billing_plans
billing_plans_profiles
billing_rates
chilli_paypal_events
hotspots
invoice
invoice_items
invoice_status
invoice_type
messages
nas
nasreload
node
operators
operators_acl
operators_acl_files
payment
payment_type
proxys
radacct
radcheck
radgroupcheck
radgroupreply
radpostauth
radreply
radusergroup
realms
userbillinfo
userinfo
root@debian:~/radius-stack/daloradius# 


# 
cd /root/radius-stack/daloradius

docker exec -i radius-mariadb mariadb -uradius -padmin radius < contrib/db/mariadb-daloradius-dictionaries.sql


# 

cd /root/radius-stack/daloradius

cat > daloradius-web.env <<'EOF'
MYSQL_HOST=radius-mariadb
MYSQL_PORT=3306
MYSQL_DATABASE=radius
MYSQL_USER=radius
MYSQL_PASSWORD=admin
DEFAULT_FREERADIUS_SERVER=freeradius
DEFAULT_CLIENT_SECRET=testing123
EOF

chmod 600 daloradius-web.env


# 
docker run -d \
  --name daloradius-web \
  --network radius-net \
  --restart unless-stopped \
  --env-file ./daloradius-web.env \
  -v daloradius-data:/data \
  -p 8080:80 \
  -p 8000:8000 \
  daloradius-web


# 
grep -n -i -A25 -B2 'CREATE TABLE.*rates' contrib/db/mariadb-daloradius.sql


#
grep -RniE 'required.*tables|base tables|billing_rates' .



#
sed -n '341,355p' init.sh

#
grep -n -F -A25 -B5 'CREATE TABLE `rates`' contrib/db/mariadb-daloradius.sql


# 
grep -RniE 'CREATE TABLE.*rates|Table structure for table.*rates' contrib/db --include='*.sql'

sed -n '335,380p' init.sh

#
grep -RniE "CONFIG_DB_TBL.*RATES|['\"]rates['\"]" app/


#
cd /root/radius-stack/daloradius

sed -i 's/payment_type proxys rates/payment_type proxys/' init.sh

sed -n '345,353p' init.sh


#
docker build -t daloradius-web .


#
docker rm -f daloradius-web


# 

docker run -d \
  --name daloradius-web \
  --network radius-net \
  --restart unless-stopped \
  --env-file /root/radius-stack/daloradius/daloradius-web.env \
  -v daloradius-data:/data \
  -p 8080:80 \
  -p 8000:8000 \
  daloradius-web



#
docker ps
docker logs --tail 50 daloradius-web



# go to

serverip:8000
Username: administrator

Password: radius


# to the bottom
nano /root/radius-stack/freeradius/raddb/clients.conf

client eap110 {
    ipaddr = 172.16.10.204
    secret = admin
    shortname = eap110
}

#
docker exec freeradius freeradius -XC

xpected output:
config ok

#
docker restart freeradius