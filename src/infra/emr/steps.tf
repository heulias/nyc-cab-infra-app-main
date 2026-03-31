resource "aws_emr_step" "ingestion" {
  cluster_id = aws_emr_cluster.nyc_cab.id
  name       = "ingestion"

  hadoop_jar_step {
    jar = "command-runner.jar"

    args = [
      "spark-submit",
      "s3://bucket/emr/ingestion.py",
      "--input_s3_path", "s3://bucket/transient/",
      "--processing_window_id", "1",
      "--dataset", "yellow",
      "--file_format", "parquet"
    ]
  }
}

resource "aws_emr_step" "harmonization" {
  cluster_id = aws_emr_cluster.nyc_cab.id
  name       = "harmonization"

  depends_on = [aws_emr_step.ingestion]

  hadoop_jar_step {
    jar = "command-runner.jar"

    args = [
      "spark-submit",
      "s3://bucket/emr/harmonization.py",
      "--dataset", "yellow",
      "--processing_window_id", "1"
    ]
  }
}

resource "aws_emr_step" "spec" {
  cluster_id = aws_emr_cluster.nyc_cab.id
  name       = "spec"

  depends_on = [aws_emr_step.harmonization]

  hadoop_jar_step {
    jar = "command-runner.jar"

    args = [
      "spark-submit",
      "s3://bucket/emr/spec.py",
      "--processing_window_id", "1"
    ]
  }
}