from sqlalchemy import create_engine, literal_column
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine('sqlite:///flashcard.db?check_same_thread=False')
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()


class Flashcard(Base):
    __tablename__ = 'flashcard'

    id = Column(Integer, primary_key=True)
    question = Column(String)
    answer = Column(String)
    box_id = Column(Integer)

Base.metadata.create_all(engine)


def update_flashcard(flashcard):
    print("""press "d" to delete the flashcard:\npress "e" to edit the flashcard:""")
    option = input()
    match option:
        case "d":
            query = session.query(Flashcard)
            query.filter(Flashcard.id == flashcard.id).delete()
            session.commit()
        case "e":
            print(f"current question: {flashcard.question}")
            print("please write a new question:")
            question = input()
            if question:
                print(f"current answer: {flashcard.answer}")
                print("please write a new answer:")
                answer = input()
                if answer:
                    query = session.query(Flashcard)
                    flashcard_filter = query.filter(Flashcard.id == flashcard.id)
                    flashcard_filter.update({"question": question, "answer": answer})
                    session.commit()
        case _:
            print(f"{option} is not an option")

def practice(flashcard):
    print("""press "y" to see the answer:\npress "n" to skip:\npress "u" to update:""")
    help_selection = input()
    match help_selection:
        case "y":
            print(f"Answer: {flashcard.answer}")
            learning_menu(flashcard)
        case "n":
            pass
        case "u":
            update_flashcard(flashcard)
        case _:
            practice(flashcard)

def practice_flashcards():
    flashcards = session.query(Flashcard).all()
    for flashcard in flashcards:
        print(f"Question: {flashcard.question}")
        practice(flashcard)
    start_menu()

def start_menu():
    display_start_menu()
    choice = input()
    process_start_selection(choice)

def flashcard_menu():
    display_flashcard_menu()
    flashcard_option = input()
    process_flashcard_selection(flashcard_option)

def learning_menu(flashcard):
    print("""press "y" if your answer is correct:\npress "n" if your answer is wrong:""")
    learning_option = input()
    process_learning_selection(learning_option, flashcard)


def process_learning_selection(option, flashcard):
    match option:
        case "y":
            query = session.query(Flashcard)
            flashcard_filter = query.filter(Flashcard.id == flashcard.id)
            if flashcard.box_id == 3:
                flashcard_filter.delete()
            else:
                flashcard_filter.update(
                {
                        Flashcard.box_id: literal_column("box_id") + 1
                    },
                    synchronize_session=False
                )
            session.commit()
        case "n":
            query = session.query(Flashcard)
            flashcard_filter = query.filter(Flashcard.id == flashcard.id)
            flashcard_filter.update({"box_id": 1})
            session.commit()
        case _:
            print(f"{option} is not an option")
            learning_menu(flashcard)

def process_flashcard_selection(option):
    match option:
        case "1":
            question = ""
            answer = ""
            while question in ("", " "):
                print("Question:")
                question = input()
            while answer in ("", " "):
                print("Answer:")
                answer = input()
            flashcard = Flashcard(question=question, answer=answer, box_id=1)
            session.add(flashcard)
            session.commit()
            flashcard_menu()
        case "2":
            start_menu()
        case _:
            print(f"{option} is not an option")
            flashcard_menu()

def display_start_menu():
    print("1. Add flashcards")
    print("2. Practice flashcards")
    print("3. Exit")

def display_flashcard_menu():
    print("1. Add a new flashcard")
    print("2. Exit")

def process_start_selection(choice):
    match choice:
        case "1":
            flashcard_menu()
        case "2":
            flashcards = session.query(Flashcard).all()
            if not flashcards:
                print("There is no flashcard to practice!")
                start_menu()
            else:
                practice_flashcards()
        case "3":
            print("Bye!")
        case _:
            print(f"{choice} is not an option")
            start_menu()

def main():
    start_menu()


if __name__ == "__main__":
    main()
