MEDIAN_TYPE = "decimal(16,3)"


def following_skills(skills: Column, index: Column) -> Column:
    return F.slice(skills, index + 2, F.size(skills) - index - 1)


def count_stacks(vacancies: DataFrame) -> DataFrame:
    skills = F.col("skills")
    singles = F.transform(skills, lambda skill: F.array(skill))
    pairs = F.flatten(
        F.transform(
            skills,
            lambda first, i: F.transform(
                following_skills(skills, i), lambda second: F.array(first, second)
            ),
        )
    )
    triples = F.flatten(
        F.transform(
            skills,
            lambda first, i: F.flatten(
                F.transform(
                    following_skills(skills, i),
                    lambda second, j: F.transform(
                        following_skills(skills, i + j + 1),
                        lambda third: F.array(first, second, third),
                    ),
                )
            ),
        )
    )
    return (
        vacancies.select(
            F.explode(F.concat(singles, pairs, triples)).alias("skills"),
            "salary_net_rub",
            "salary_net_hw3_rub",
        )
        .withColumn("stack_size", F.size("skills"))
        .groupBy("stack_size", "skills")
        .agg(
            F.count("*").alias("vacancy_count"),
            F.count("salary_net_rub").alias("salary_count"),
            F.median("salary_net_rub").cast(MEDIAN_TYPE).alias("median"),
            F.count("salary_net_hw3_rub").alias("hw3_salary_count"),
            F.median("salary_net_hw3_rub").cast(MEDIAN_TYPE).alias("hw3_median"),
        )
    )
