resource "aws_glue_catalog_database" "sor" { 
    name = "nyc_cab_database_sor" 
    description  = "Camada sor"
    location_uri = "s3://nyc-cab-${var.account_id}-sor/" 
}

resource "aws_glue_catalog_database" "sot" { 
    name = "nyc_cab_database_sot" 
    description  = "Camada sot"
    location_uri = "s3://nyc-cab-${var.account_id}-sot/" 
}

resource "aws_glue_catalog_database" "spec"   { 
    name = "nyc_cab_database_spec" 
    description  = "Camada spec"
    location_uri = "s3://nyc-cab-${var.account_id}-spec/" 
}

resource "aws_glue_catalog_database" "rejected"   { 
    name = "nyc_cab_database_rejected" 
    description  = "Camada trash"
    location_uri = "s3://nyc-cab-${var.account_id}-trash/" 
}
resource "aws_glue_catalog_database" "featurestore"   { 
    name = "nyc_cab_database_featurestore" 
    description  = "Camada featurestore"
    location_uri = "s3://nyc-cab-${var.account_id}-featurestore/" 
}

resource "aws_glue_catalog_database" "metadatainference"   { 
    name = "nyc_cab_database_metadatainference" 
    description  = "Camada de metadados do modelo de inferência"
    location_uri = "s3://nyc-cab-${var.account_id}-metadatainference/" 
}