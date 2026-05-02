from langchain_core.prompts import ChatPromptTemplate


class CustomChatPromptTemplate(ChatPromptTemplate):
    @classmethod
    def from_txt_file(cls, file):
        with open(file, "r") as fp:
            contents = fp.read()
        return cls.from_template(contents)
