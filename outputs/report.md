# Track-and-trace report (synthetic data)

## Where is my parcel

| event_time          | description                     | depot_name   | note   |
|:--------------------|:--------------------------------|:-------------|:-------|
| 2024-03-29 11:27:00 | Shipment booked                 | Glasgow Hub  |        |
| 2024-03-29 14:44:09 | Collected from sender           | Glasgow Hub  |        |
| 2024-03-29 18:32:58 | Arrived at origin depot         | Glasgow Hub  |        |
| 2024-03-30 09:48:16 | In transit                      |              |        |
| 2024-03-31 02:19:33 | Arrived at delivery depot       | Glasgow Hub  |        |
| 2024-03-31 15:22:30 | Out for delivery                | Glasgow Hub  |        |
| 2024-03-31 20:06:03 | Delivery attempted, no one home | Glasgow Hub  |        |
| 2024-04-01 13:45:24 | Out for delivery                | Glasgow Hub  |        |
| 2024-04-01 16:28:50 | Delivered                       | Glasgow Hub  |        |

## Status summary

| current_status   |   parcels |
|:-----------------|----------:|
| DELIVERED        |      2915 |
| AT_ORIGIN_DEPOT  |        25 |
| AT_DEST_DEPOT    |        15 |
| IN_TRANSIT       |        14 |
| RETURNED         |        11 |
| BOOKED           |        11 |
| COLLECTED        |         9 |

## On time by service

| service_code   |   delivered |   on_time_pct |   avg_days |
|:---------------|------------:|--------------:|-----------:|
| NEXT_DAY       |         914 |          85.3 |       1.09 |
| TWO_DAY        |         842 |          94.5 |       1.67 |
| STANDARD       |        1159 |          99.8 |       2.53 |

## On time by depot

| depot_name      |   delivered |   on_time_pct |
|:----------------|------------:|--------------:|
| Inverness Depot |         492 |          88.6 |
| Perth Depot     |         460 |          92.6 |
| Edinburgh Hub   |         505 |          94.1 |
| Dundee Depot    |         495 |          94.9 |
| Glasgow Hub     |         512 |          95.9 |
| Aberdeen Hub    |         451 |          96.5 |

## Failed attempts by driver

| driver          | depot_name      |   failed_attempts |
|:----------------|:----------------|------------------:|
| Tunde Fraser    | Inverness Depot |                30 |
| Isla MacLeod    | Edinburgh Hub   |                26 |
| Eilidh Reid     | Edinburgh Hub   |                23 |
| Euan Adeyemi    | Perth Depot     |                14 |
| Mairi Bello     | Inverness Depot |                12 |
| Tunde Hussain   | Glasgow Hub     |                11 |
| Hamish Bello    | Dundee Depot    |                10 |
| Lewis Robertson | Aberdeen Hub    |                10 |
| Olu MacLeod     | Perth Depot     |                10 |
| Ngozi Ross      | Dundee Depot    |                10 |

## Stuck parcels

| tracking_number   | current_status   | status_time         | last_depot      |
|:------------------|:-----------------|:--------------------|:----------------|
| TT0000000634      | AT_ORIGIN_DEPOT  | 2024-01-01 22:31:04 | Aberdeen Hub    |
| TT0000002911      | AT_DEST_DEPOT    | 2024-01-05 02:15:51 | Dundee Depot    |
| TT0000001600      | AT_DEST_DEPOT    | 2024-01-08 03:39:13 | Inverness Depot |
| TT0000001027      | BOOKED           | 2024-01-12 08:19:00 | Aberdeen Hub    |
| TT0000000769      | COLLECTED        | 2024-01-12 22:15:59 | Dundee Depot    |
| TT0000000914      | COLLECTED        | 2024-01-15 00:11:39 | Inverness Depot |
| TT0000000940      | BOOKED           | 2024-01-16 03:47:00 | Inverness Depot |
| TT0000002219      | AT_ORIGIN_DEPOT  | 2024-01-16 11:39:21 | Perth Depot     |
| TT0000002105      | AT_ORIGIN_DEPOT  | 2024-01-17 10:14:16 | Glasgow Hub     |
| TT0000000629      | AT_ORIGIN_DEPOT  | 2024-01-23 16:08:47 | Aberdeen Hub    |
