from blockchain import EGovBlockchain


def main():
    bc = EGovBlockchain(difficulty=2, storage_path="data/chain.json")

    bc.add_record(
        {
            "record_type": "land_title",
            "owner_name": "Sarah",
            "plot_number": "Plot 22, Mukono",
            "transaction": "Transferred from John to Sarah",
        }
    )
    bc.add_record(
        {
            "record_type": "business_license",
            "details": "Business License #1023 issued to Kato Bakery.",
        }
    )
    bc.add_record(
        {
            "record_type": "birth_registration",
            "details": "Birth Certificate #8790 registered for Baby Amina.",
        }
    )

    print("=== CHAIN ===")
    for b in bc.chain:
        print(b.to_dict())

    print("\n=== VERIFY ===")
    print(bc.verify_chain())


if __name__ == "__main__":
    main()


