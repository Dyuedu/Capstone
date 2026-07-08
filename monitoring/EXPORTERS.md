# VentourKids Monitoring Exporters

Prometheus now scrapes infrastructure metrics in addition to the Spring Boot
Actuator endpoint.

| Job | Target | Purpose |
|-----|--------|---------|
| `ventourkid-api` | `ventourkid-api:8080/actuator/prometheus` | Spring Boot, JVM, HTTP, media, face processing, Kafka client metrics |
| `kafka` | `kafka-exporter:9308` | Kafka broker, topic, partition, and consumer lag metrics |
| `node` | `node-exporter:9100` | Host/server CPU, memory, filesystem, and network metrics |
| `cadvisor` | `cadvisor:8080` | Docker container CPU, memory, filesystem, and network metrics |
| `s3` | `cloudwatch-exporter:9106` | AWS S3 CloudWatch metrics |
| `prometheus` | `localhost:9090` | Prometheus self-monitoring |

## S3 Notes

S3 metrics are configured in `monitoring/cloudwatch/cloudwatch-s3.yml`.

- `BucketSizeBytes` and `NumberOfObjects` are daily S3 storage metrics.
- `AllRequests`, `4xxErrors`, `5xxErrors`, and `FirstByteLatency` require S3 request metrics to be enabled on the bucket.
- The CloudWatch exporter config defaults to `ap-southeast-1`. Change the `region` value if the S3 bucket uses another AWS region.
- The exporter reads AWS credentials from `AWS_ACCESS_KEY` and `AWS_SECRET_KEY` through `docker-compose.yml`.

## Metric Safety

Keep labels low-cardinality and privacy-safe. Do not add labels such as
`studentId`, `mediaId`, `accountId`, `filename`, face vector values, or signed
S3 URLs.
