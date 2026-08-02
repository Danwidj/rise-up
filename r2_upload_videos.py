from r2 import BUCKET, s3, upload_file, download_file, delete_file, upload_dataset, download_dataset

# upload_dataset("Anomaly-Videos-Part-1/Abuse", "anomaly/abuse")
# upload_dataset("Anomaly-Videos-Part-1/Arrest", "anomaly/arrest")
# upload_dataset("Anomaly-Videos-Part-1/Arson", "anomaly/arson")
# upload_dataset("Anomaly-Videos-Part-1/Assault", "anomaly/assault")

# upload_dataset("Anomaly-Videos-Part-2/Burglary", "anomaly/burglary")
# upload_dataset("Anomaly-Videos-Part-2/Explosion", "anomaly/explosion")
# upload_dataset("Anomaly-Videos-Part-2/Fighting", "anomaly/fighting")

# upload_dataset("Anomaly-Videos-Part-3/RoadAccidents", "anomaly/road_accidents")
# upload_dataset("Anomaly-Videos-Part-3/Robbery", "anomaly/robbery")
# upload_dataset("Anomaly-Videos-Part-3/Shooting", "anomaly/shooting")

# upload_dataset("Anomaly-Videos-Part-4/Shoplifting", "anomaly/shoplifting")
# upload_dataset("Anomaly-Videos-Part-4/Stealing", "anomaly/stealing")
# upload_dataset("Anomaly-Videos-Part-4/Vandalism", "anomaly/vandalism")

# upload_dataset("Normal_Videos_for_Event_Recognition", "normal_videos")


# 1-30
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 31-80
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 81-190
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 191-300
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 301-306
# upload_dataset("Training-Normal-Videos", "normal_videos")

# Skip 307 and 308

# 309-322
# upload_dataset("Training-Normal-Videos", "normal_videos")

# skip 323

# 324-400
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 401-482 (skip 471 and 472)
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 483-550
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 551-650
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 651-750
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 751-850
# upload_dataset("Training-Normal-Videos", "normal_videos")

# 851-950
# upload_dataset("Training-Normal-Videos", "normal_videos")

upload_dataset("Testing_Normal_Videos_Anomaly", "normal_videos")


print("Upload completed.")