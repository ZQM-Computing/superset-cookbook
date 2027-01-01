# Superset dashboards and datasources: configuration, access, and query discipline

> **Evidence boundary.** This page is design guidance written from the
> upstream Apache Superset model. It is not runtime-validated in this
> repository: the only runnable pattern here is the offline chart-definition
> fixture in `examples/pattern.py`, which needs no Superset server, Docker,
> database, or browser. Verify configuration keys and feature availability
> against the Superset release you pin, because options move between
> releases.

## Two databases, two jobs

Every Superset deployment involves at least two distinct data stores, and
confusing them causes most early damage. The metadata database holds
Superset's own state: users, roles, dashboards, charts, saved queries, and
datasource definitions. It needs a real database engine such as Postgres in
any shared deployment; the bundled SQLite option is for evaluation only and
will punish concurrent use. Analytics datasources are the warehouses and
databases your charts query. Superset connects to them with SQLAlchemy
drivers, so each datasource needs its driver installed in the Superset
environment, and a missing driver presents as a connection failure that has
nothing to do with the database being down.

Give Superset a dedicated, read-only account on each analytics database.
That single decision prevents SQL Lab accidents from becoming data-loss
incidents, makes query auditing in the warehouse meaningful, and forces an
honest conversation about which schemas are actually for reporting. Keep
DML in SQL Lab disabled unless there is a specific, reviewed reason, and
remember that "read-only" still permits expensive queries: warehouse-side
statement timeouts and resource groups are part of the deployment, not an
afterthought.

## Configuration that matters

Superset is configured through a Python configuration file, conventionally
`superset_config.py`, pointed to by an environment variable. The settings
that deserve deliberate values rather than defaults include the application
secret key (generate a long random value, store it in a secret manager, and
understand that rotating it invalidates sessions and encrypted datasource
credentials), the metadata database connection, cache backends for query
results and thumbnails, and the Celery broker and result backend if you use
asynchronous query execution, alerts, or scheduled reports. Those async
features need worker and scheduler processes running beside the web server;
a deployment that enables alerts in configuration but never runs the
scheduler fails silently, which is the worst failure mode a reporting tool
has.

Deploy with pinned image tags and a documented upgrade path: back up the
metadata database, run the database migration and initialization commands
for the new version in the documented order, and only then swap the web
containers. Skipping migrations after an image upgrade produces a server
that starts and then errors on ordinary pages.

## Datasets, metrics, and geospatial data

Charts are built on datasets, which are either physical tables or virtual
datasets defined by SQL. Virtual datasets are where business logic hides:
review them like code, keep their SQL in version control where practical,
and name them for what they represent rather than which dashboard needed
them first. Define metrics once, in the dataset, with descriptions, instead
of re-deriving them per chart; two charts computing "revenue" differently is
a governance failure that looks like a data failure. The offline fixture in
this repository flattens a chart definition into type, datasource, and
metrics — that review record is the minimum to capture when auditing what a
dashboard actually shows.

For geospatial tables, Superset's deck.gl based charts plot latitude and
longitude columns; they do not understand geometry types natively. Prepare
reporting tables or views that expose plain latitude/longitude numeric
columns alongside the geometry, decide which coordinate reference system
those numbers are in (web maps expect WGS84 longitude/latitude), and
document it on the dataset. Aggregating points server-side before they reach
the browser matters at scale: a chart that ships a million rows to the
client to draw a heatmap will be slow in exactly the meetings where it is
shown.

## Access control

Superset ships with Admin, Alpha, and Gamma roles as starting points: Admin
controls everything, Alpha can create datasources and charts, Gamma is
largely a consumer. Build custom roles from these rather than handing out
Admin for convenience. Row-level security rules can restrict which rows a
role sees in a dataset, which is powerful and easy to get subtly wrong;
test them with an account that actually holds the restricted role, because
administrators bypass the very rules you are trying to verify. Dashboard
access, dataset access, and datasource access are separate grants, and a
user who can see a dashboard but not its dataset gets errors, while a user
with dataset access can often reach data beyond the one dashboard you meant
to share. Grant at the narrowest level that works.

## Validation and failure modes

Before publishing a dashboard, reconcile at least one number on it against
a direct query on the source database, check the time range and timezone
behaviour explicitly (Superset, the warehouse, and the viewer may each have
a different idea of "today"), and load it as a non-admin user. Watch for
these recurring failures: charts timing out because the underlying query
scans an unpartitioned table, caches serving stale results after a data
reload, thumbnails and alerts failing because the worker tier is down while
the web tier looks healthy, and embedded or exported dashboards leaking
filter values nobody intended to share.

## Security posture

Put Superset behind TLS, integrate authentication with your identity
provider where possible, and treat datasource credentials as production
secrets: encrypted at rest by the secret key, never pasted into charts,
saved queries, or screenshots. SQL Lab is a powerful tool; who gets it, and
against which datasources, is a security decision. Finally, export
dashboards and datasets on a schedule as a backup of the reporting layer,
and test importing them into a clean instance, because the metadata database
backup and the export bundle protect against different accidents.
