"""Profiles and analyzes clusters."""

from __future__ import annotations

import pandas as pd
from telco_churn.data.schema import TARGET_COLUMN

class SegmentAnalyzer:
    def __init__(self, data_with_clusters: pd.DataFrame):
        self.data = data_with_clusters
        
    def generate_profiles(self) -> pd.DataFrame:
        """Calculates key metrics for each cluster."""
        
        profiles = []
        for cluster_id, group in self.data.groupby("Cluster"):
            # Base metrics
            size = len(group)
            
            # Numeric metrics
            numeric_cols = group.select_dtypes(include=["number"]).columns
            numeric_means = group[numeric_cols].mean().to_dict()
            
            # Categorical modes
            cat_cols = group.select_dtypes(exclude=["number"]).columns
            cat_modes = group[cat_cols].mode().iloc[0].to_dict()
            
            # Target (Churn rate) if it exists
            churn_rate = None
            if TARGET_COLUMN in group.columns:
                target_vals = group[TARGET_COLUMN].map({"Yes": 1, "No": 0})
                churn_rate = target_vals.mean()
                
            profile = {
                "Cluster": cluster_id,
                "Size": size,
                "Size_Pct": size / len(self.data) * 100
            }
            if churn_rate is not None:
                profile["Churn_Rate"] = churn_rate
                
            profile.update({f"Mean_{k}": v for k, v in numeric_means.items() if k != "Cluster"})
            profile.update({f"Mode_{k}": v for k, v in cat_modes.items() if k != TARGET_COLUMN})
            
            profiles.append(profile)
            
        return pd.DataFrame(profiles).set_index("Cluster")
        
    def generate_reports(self, output_dir: Path, silhouette: float) -> None:
        """Generates markdown summary and JSON statistics."""
        import json
        
        stats = []
        md_lines = ["# Customer Segmentation Summary\n"]
        
        for cluster_id, group in self.data.groupby("Cluster"):
            size = len(group)
            pct = size / len(self.data) * 100
            
            def get_mean(col: str) -> float:
                if col in group.columns:
                    return pd.to_numeric(group[col], errors='coerce').mean()
                return 0.0
                
            def get_dist(col: str) -> dict[str, float]:
                if col in group.columns:
                    return group[col].value_counts(normalize=True).to_dict()
                return {}
                
            monthly = get_mean("MonthlyCharges")
            tenure = get_mean("tenure")
            total = get_mean("TotalCharges")
            
            churn_rate = 0.0
            if TARGET_COLUMN in group.columns:
                target_vals = group[TARGET_COLUMN].map({"Yes": 1, "No": 0})
                churn_rate = target_vals.mean()
                
            contract_dist = get_dist("Contract")
            internet_dist = get_dist("InternetService")
            
            chars = []
            if churn_rate > 0.4:
                chars.append("High Churn Risk")
                action = "Immediate retention campaign with heavy discounts."
                name = f"High-Risk Flight (Cluster {cluster_id})"
            elif tenure > 40 and churn_rate < 0.15:
                chars.append("Loyal & Tenured")
                action = "Upsell premium services and reward loyalty."
                name = f"Loyal Champions (Cluster {cluster_id})"
            elif tenure < 12 and monthly > 70:
                chars.append("New & High Spend")
                action = "Onboarding support to ensure early satisfaction."
                name = f"New High-Rollers (Cluster {cluster_id})"
            else:
                chars.append("Average Engagement")
                action = "Monitor engagement and maintain standard comms."
                name = f"Standard Base (Cluster {cluster_id})"
                
            stats.append({
                "cluster_id": int(cluster_id),
                "segment_name": name,
                "size": int(size),
                "percentage_of_customers": float(pct),
                "churn_rate": float(churn_rate),
                "silhouette_score": float(silhouette)
            })
            
            c_str = ", ".join(f"{k}: {v:.1%}" for k, v in contract_dist.items())
            i_str = ", ".join(f"{k}: {v:.1%}" for k, v in internet_dist.items())
            
            md_lines.append(f"## {name}")
            md_lines.append(f"- **Number of customers**: {size}")
            md_lines.append(f"- **Percentage of total customers**: {pct:.1f}%")
            md_lines.append(f"- **Average tenure**: {tenure:.1f} months")
            md_lines.append(f"- **Average monthly charges**: ${monthly:.2f}")
            md_lines.append(f"- **Average total charges**: ${total:.2f}")
            md_lines.append(f"- **Contract distribution**: {c_str}")
            md_lines.append(f"- **Internet service distribution**: {i_str}")
            md_lines.append(f"- **Churn rate**: {churn_rate:.1%}")
            md_lines.append(f"- **Key behavioral characteristics**: {', '.join(chars)}")
            md_lines.append(f"- **Recommended business action**: {action}")
            md_lines.append("")
            
        with (output_dir / "segment_statistics.json").open("w") as f:
            json.dump(stats, f, indent=2)
            
        with (output_dir / "segment_summary.md").open("w") as f:
            f.write("\n".join(md_lines))
