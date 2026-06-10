opcodes = {
    "add": "0110011", "sub": "0110011", "slt": "0110011", "srl": "0110011", "or": "0110011", "and": "0110011",
    "addi": "0010011", "subi": "0010011", "lw": "0000011", "jalr": "1100111",
    "sw": "0100011", "beq": "1100011", "bne": "1100011", "blt": "1100011",
    "jal": "1101111", "auipc": "0010111", "mul": "0110011", "div": "0110011", "xor": "0110011"
}

FUNCT3 = {
    "add": "000", "sub": "000", "slt": "010", "srl": "101", "or": "110", "and": "111",
    "addi": "000", "subi": "000", "lw": "010", "jalr": "000",
    "sw": "010", "beq": "000", "bne": "001", "blt": "100",
    "mul": "000", "div": "100", "xor": "100"
}

FUNCT7 = {
    "add": "0000000", "sub": "0100000", "slt": "0000000", "srl": "0000000", "or": "0000000", "and": "0000000",
    "mul": "0000001", "div": "0000001", "xor": "0000000"
}

registers = {
    "zero": "00000", "ra": "00001", "sp": "00010", "gp": "00011",
    "x0": "00000", "x1": "00001", "x2": "00010", "x3": "00011",
    "x4": "00100", "x5": "00101", "x6": "00110", "x7": "00111",
    "x8": "01000", "x9": "01001", "x10": "01010", "x11": "01011",
    "tp": "00100", "t0": "00101", "t1": "00110", "t2": "00111",
    "s0": "01000", "s1": "01001", "a0": "01010", "a1": "01011",
    "a2": "01100", "a3": "01101", "a4": "01110", "a5": "01111",
    "a6": "10000", "a7": "10001", "s2": "10010", "s3": "10011",
    "s4": "10100", "s5": "10101", "s6": "10110", "s7": "10111",
    "s8": "11000", "s9": "11001", "s10": "11010", "s11": "11011",
    "t3": "11100", "t4": "11101", "t5": "11110", "t6": "11111"
}

def breakinstruction(line):
    line = line.strip()
    if not line:
        return None, []
    
    line = line.replace(",", " ")
    line = line.replace("(", " ")
    line = line.replace(")", " ")
    
    
    parts = line.split()

    if len(parts) < 2: 
        return parts[0], []

    main_instruction = parts[0] 
    operands = parts[1:]  

    return main_instruction, operands



def convert_imm_to_binary(immediate,bits):
    immediate = int(immediate)
    if immediate<0:
        immediate = (1 << bits)+immediate
    return format(immediate,f'0{bits}b')   

def r_type(line):
    main_instruction,operands = breakinstruction(line)
    rd, rs1, rs2 = operands
    return (
        FUNCT7[main_instruction] + registers[rs2] + registers[rs1] + FUNCT3[main_instruction] +
        registers[rd] + opcodes[main_instruction]
    )



def i_type(line):
    main_intruction,operands = breakinstruction(line)
    rd = operands[0]
    for k in range(1,len(operands)):
        if operands[k].isdigit()==True:
            imm = operands[k]
        if operands[k].isdigit()==False:
            rs1 = operands[k]
        
    imm_binary = convert_imm_to_binary(imm,12)
    return( imm_binary + registers[rs1] + FUNCT3[main_intruction] + registers[rd] + opcodes[main_intruction])



def j_type(line):
    main_instruction,operands = breakinstruction(line)
    rd, imm = operands
    imm_binary = convert_imm_to_binary(imm,20)
    imm_final = imm_binary[0] + imm_binary[10:1:-1] + imm_binary[11] + imm_binary[19:11:-1]
    
    return ( imm_final + registers[rd] + opcodes[main_instruction] )


def s_type(line):
    main_instruction,operands = breakinstruction(line)
    rs2, imm, rs1 = operands
    imm = int(imm)
    imm_binary = convert_imm_to_binary(imm,12)
    imm_upperhalf = imm_binary[0:7]
    imm_lowerhalf = imm_binary[7:len(imm_binary)]
    
    return ( imm_upperhalf  + registers[rs2] + registers[rs1] + FUNCT3[main_instruction] + imm_lowerhalf + opcodes[main_instruction])


def b_type(line):
    main_instruction,operands = breakinstruction(line)
    rs1, rs2, imm = operands
    imm = int(imm)
    imm_binary = convert_imm_to_binary(imm,13)
    return ( imm_binary[0] + imm_binary[1:7] + registers[rs2] + registers[rs1] + FUNCT3[main_instruction] + imm_binary[8:12] + imm_binary[7] + opcodes[main_instruction])
    


    

def assemble_instruction(line):
    main_instruction,operands = breakinstruction(line)
    opcode = list(opcodes.keys())
    func3 = list(FUNCT3.keys())
    func7 = list(FUNCT7.keys())
    if main_instruction == " ":
        return None
    if main_instruction in func7:
        return r_type(line)
    elif main_instruction in opcode and main_instruction in func3:
        return i_type(line)
    elif main_instruction in opcode and main_instruction in ["sw"]:
        return s_type(line)
    elif main_instruction in opcode and main_instruction in ["beq","bne","blt"]:
        return b_type(line)
    elif main_instruction in opcode and main_instruction=="jal":
        return j_type(line)
    
    
    return "Error due to entered unsupported main instruction"


def main_function():
    binary_intructions = []
    with open("inputfile.txt","r") as data:
        lines = data.readlines()
        for i in lines:
            i = i.strip()
            binary_equivalent = assemble_instruction(i.strip())
            if "unsupported" in binary_equivalent:
                print(f"Error due to line {lines.index(i)+1}")
                continue
            
            binary_intructions.append(binary_equivalent)

    with open("output.txt","w") as output:
        for data in binary_intructions:
            output.write(data +"\n")
            
main_function()
        
    
    


        
    


    